"""Rule message: `/rule` turns `rules.md` into an embed.

The file is read again on every use, so editing the rules is editing that file
— no restart, no command to reload it. Its format is plain Markdown:

    # Title of the embed
    Text under the title.

    ## A rule
    What the rule says.

Everything before the first `##` is the description, and every `##` heading
becomes a field of the embed.
"""

import logging

import discord
from discord import app_commands
from discord.ext import commands

from config import CONFIG, Roles, Emojis, Colors

logger = logging.getLogger("photon.rules")

# Hard limits of the Discord API.
MAX_TITLE = 256
MAX_DESCRIPTION = 4096
MAX_FIELD_NAME = 256
MAX_FIELD_VALUE = 1024
MAX_FIELDS = 25
MAX_TOTAL = 6000


def build_embed(text: str) -> discord.Embed:
    """Build the rule embed out of the Markdown of the rules file."""
    title = "Rules"
    description: list[str] = []
    fields: list[tuple[str, list[str]]] = []
    for line in text.splitlines():
        line = line.rstrip()
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            fields.append((line[3:].strip(), []))
        elif fields:
            fields[-1][1].append(line)
        else:
            description.append(line)

    embed = discord.Embed(
        title=title[:MAX_TITLE],
        description="\n".join(description).strip()[:MAX_DESCRIPTION] or None,
        color=CONFIG.colors[Colors.PRIMARY],
    )
    for name, body in fields[:MAX_FIELDS]:
        value = "\n".join(body).strip()
        embed.add_field(
            name=name[:MAX_FIELD_NAME],
            value=value[:MAX_FIELD_VALUE] if value else "\u200b",
            inline=False,
        )
    return embed


class Rules(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="rules", description="Post the rules of the server.")
    @app_commands.guild_only()
    @app_commands.checks.has_role(CONFIG.roles[Roles.MAINTAINER])
    async def rules(self, interaction: discord.Interaction) -> None:
        try:
            text = CONFIG.files.rules.read_text(encoding="utf-8").format(rulebooktitle=CONFIG.emojis[Emojis.RULE_BOOK_TITLE])
        except OSError as error:
            logger.error("Could not read %s: %s", CONFIG.files.rules, error)
            await interaction.response.send_message(
                f"`{CONFIG.files.rules.name}` could not be read.", ephemeral=True
            )
            return
        embed = build_embed(text)
        if len(embed) > MAX_TOTAL:
            await interaction.response.send_message(
                f"`{CONFIG.files.rules.name}` is too long for one embed: "
                f"{len(embed)} characters for a limit of {MAX_TOTAL}.",
                ephemeral=True,
            )
            return
        await interaction.channel.send(embed=embed)
        await interaction.response.send_message("Rules posted.", ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Rules(bot))
