"""Beta tester program: an apply button, private tickets and their transcript.

`/button` posts a message holding nothing but a button. Clicking it opens a
private channel in the beta category, visible only to the applicant and the
maintainer role. A maintainer ends it with `/close`, which sends the applicant
a plain text transcript and deletes the channel.
"""

from functions.logs import _add_log
import io
import logging
import re
from datetime import datetime, timezone

import discord
from discord import app_commands
from discord.ext import commands

from config import CONFIG, Roles, Categories, Channels, LogTemplates

logger = logging.getLogger("photon.beta")

#: Static, so the button keeps working after a restart.
APPLY_CUSTOM_ID = "photon:beta:apply"

#: Written in the channel topic to remember who the ticket belongs to, which
#: saves keeping a database around just for that.
_OWNER_TAG = re.compile(r"beta:(\d+)")


def _ticket_owner_id(channel: discord.abc.GuildChannel) -> int | None:
    """Return the ID of the member a ticket channel belongs to."""
    if not isinstance(channel, discord.TextChannel):
        return None
    if channel.category_id != CONFIG.categories[Categories.BETA]:
        return None
    match = _OWNER_TAG.search(channel.topic or "")
    return int(match.group(1)) if match else None


async def _open_ticket(interaction: discord.Interaction) -> None:
    """Open the private channel of the member that clicked the button."""
    await interaction.response.defer(ephemeral=True)
    guild = interaction.guild
    member = interaction.user
    if guild is None or not isinstance(member, discord.Member):
        await interaction.followup.send(
            "This button only works inside the server.", ephemeral=True
        )
        return

    category = guild.get_channel(CONFIG.categories[Categories.BETA])
    maintainers = guild.get_role(CONFIG.roles[Roles.MAINTAINER])
    if not isinstance(category, discord.CategoryChannel) or maintainers is None:
        logger.error(
            "Beta category %s or maintainer role %s not found in guild %s",
            CONFIG.categories[Categories.BETA],
            CONFIG.roles[Roles.MAINTAINER],
            guild.id,
        )
        await interaction.followup.send(
            "The beta tester program is not set up correctly, "
            "please warn a maintainer.",
            ephemeral=True,
        )
        return

    for channel in category.text_channels:
        if _ticket_owner_id(channel) == member.id:
            await interaction.followup.send(
                f"You already have an open application in {channel.mention}.",
                ephemeral=True,
            )
            return

    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        guild.me: discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            read_message_history=True,
            manage_channels=True,
        ),
        member: discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            read_message_history=True,
            attach_files=True,
            embed_links=True,
        ),
        maintainers: discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            read_message_history=True,
            attach_files=True,
            embed_links=True,
        ),
    }
    try:
        channel = await guild.create_text_channel(
            name=f"beta-{member.name}"[:100],
            category=category,
            overwrites=overwrites,
            topic=f"Beta tester application of {member} · beta:{member.id}",
            reason=f"Beta tester application of {member} ({member.id})",
        )
    except discord.Forbidden:
        logger.error("Missing permissions to create a ticket in %s", category.id)
        await interaction.followup.send(
            "I am not allowed to open a ticket, please warn a maintainer.",
            ephemeral=True,
        )
        return

    await channel.send(
        f"{member.mention} applied to the beta tester program. "
        f"{maintainers.mention} will have a look.\n"
        "Tell us what you would like to test and on which setup."
    )
    await interaction.followup.send(
        f"Your application is open in {channel.mention}.", ephemeral=True
    )
    logger.info("Opened beta ticket %s for %s", channel.id, member.id)


class _ApplyRow(discord.ui.ActionRow):
    @discord.ui.button(style=discord.ButtonStyle.primary, custom_id=APPLY_CUSTOM_ID)
    async def apply(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        await _open_ticket(interaction)


class ApplyView(discord.ui.LayoutView):
    """The message posted by `/button`: one button, nothing else.

    A layout view is used because it is the only kind of message Discord lets
    hold components and no text at all.
    """

    def __init__(self, label: str = "Apply") -> None:
        super().__init__(timeout=None)
        row = _ApplyRow()
        row.apply.label = (label.strip() or "Apply")[:80]
        self.add_item(row)


async def _transcript(channel: discord.TextChannel, closed_by: discord.Member) -> bytes:
    """Build the plain text transcript of a ticket."""
    header = [
        f"Beta tester application — #{channel.name}",
        f"Server: {channel.guild.name}",
        f"Opened: {channel.created_at:%Y-%m-%d %H:%M UTC}",
        f"Closed: {datetime.now(timezone.utc):%Y-%m-%d %H:%M UTC} by {closed_by}",
        "-" * 60,
    ]
    lines: list[str] = []
    async for message in channel.history(limit=None, oldest_first=True):
        body = message.clean_content
        if message.attachments:
            attachments = " ".join(a.url for a in message.attachments)
            body = f"{body} {attachments}".strip()
        lines.append(f"[{message.created_at:%Y-%m-%d %H:%M}] {message.author}: {body}")
    return "\n".join(header + (lines or ["(no message)"])).encode("utf-8")


class Beta(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(
        name="button",
        description="Post the button that opens a beta tester application.",
    )
    @app_commands.describe(title="Text written on the button")
    @app_commands.guild_only()
    @app_commands.checks.has_role(CONFIG.roles[Roles.STAFF])
    async def button(self, interaction: discord.Interaction, title: str) -> None:
        await interaction.channel.send(view=ApplyView(title))
        await interaction.response.send_message("Button posted.", ephemeral=True)

    @app_commands.command(
        name="close",
        description="Close this beta tester application and send its transcript.",
    )
    @app_commands.guild_only()
    @app_commands.checks.has_role(CONFIG.roles[Roles.MAINTAINER])
    async def close(self, interaction: discord.Interaction) -> None:
        channel = interaction.channel
        owner_id = _ticket_owner_id(channel)
        if owner_id is None:
            await interaction.response.send_message(
                "This channel is not a beta tester application.", ephemeral=True
            )
            return

        await interaction.response.defer(ephemeral=True)
        transcript = await _transcript(channel, interaction.user)
        sent = False
        try:
            owner = await self.bot.fetch_user(owner_id)
            file = discord.File(
                io.BytesIO(transcript), filename=f"{channel.name}.txt"
            )
            await owner.send(
                f"Your beta tester application on **{channel.guild.name}** has "
                "been closed. Here is the transcript.",
                file=file,
            )
            sent = True
        except (discord.Forbidden, discord.HTTPException) as error:
            logger.warning("Could not send the transcript to %s: %s", owner_id, error)

        try:
            log_file = discord.File(
                io.BytesIO(transcript), filename=f"{channel.name}.txt"
            )
            await _add_log(channel.guild, LogTemplates.BETA_TESTING_APPLICATION_CLOSED, interaction.user.id, file=log_file)
        except (discord.Forbidden, discord.HTTPException) as error:
            logger.warning("Could not send the transcript in logs channel %s: %s", CONFIG.channels[Channels.LOGS], error)

        await interaction.followup.send(
            "Closing the application, transcript sent."
            if sent
            else "Closing the application, but the transcript could not be "
            "sent — the applicant has direct messages closed or left the server.",
            ephemeral=True,
        )
        await channel.delete(reason=f"Beta application closed by {interaction.user}")
        logger.info("Closed beta ticket %s of %s", channel.id, owner_id)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Beta(bot))
