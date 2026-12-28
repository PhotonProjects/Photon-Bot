"""Entry point of the Photon Discord bot."""

import asyncio
import logging
import sys

import discord
from discord import app_commands
from discord.ext import commands

from config import TOKEN, CONFIG
from cogs.beta import ApplyView

COGS = ("beta", "rules", "welcome")

logging.basicConfig(
    format="[{asctime}] [{levelname:<8}] {name}: {message}",
    datefmt="%Y-%m-%d %H:%M:%S",
    style="{",
    level=logging.INFO,
)
logger = logging.getLogger("photon.bot")


class PhotonBot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.none()
        # Channels, roles and permissions.
        intents.guilds = True
        # Privileged: the join and leave messages.
        intents.members = True
        # Privileged: the text of the messages a ticket transcript is made of.
        intents.message_content = True
        intents.guild_messages = True
        super().__init__(
            command_prefix=commands.when_mentioned,
            intents=intents,
            help_command=None,
            allowed_mentions=discord.AllowedMentions(
                everyone=False, roles=True, users=True
            ),
        )
        self.tree.on_error = self.on_app_command_error

    async def setup_hook(self) -> None:
        for cog in COGS:
            await self.load_extension(f"cogs.{cog}")
            logger.info("Loaded cog %s", cog)
        # The beta tester button outlives the message it was posted in, so its
        # view has to be registered again on every start.
        self.add_view(ApplyView())
        guild = discord.Object(id=CONFIG.main_guild)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)
        logger.info("Commands synced to guild %s", CONFIG.main_guild)

    async def on_ready(self) -> None:
        logger.info("Logged in as %s (ID: %s)", self.user, self.user.id)

    async def on_app_command_error(
        self, interaction: discord.Interaction, error: app_commands.AppCommandError
    ) -> None:
        if isinstance(error, (app_commands.MissingRole, app_commands.MissingAnyRole)):
            message = "You are not allowed to use this command."
        elif isinstance(error, app_commands.NoPrivateMessage):
            message = "This command only works inside the server."
        else:
            logger.exception(
                "Command %s failed",
                interaction.command.name if interaction.command else "?",
                exc_info=error,
            )
            message = "Something went wrong while running this command."
        if interaction.response.is_done():
            await interaction.followup.send(message, ephemeral=True)
        else:
            await interaction.response.send_message(message, ephemeral=True)


def main() -> int:
    bot = PhotonBot()
    try:
        bot.run(TOKEN, log_handler=None)
    except discord.LoginFailure:
        logger.error("Discord refused the token, check TOKEN in the environment")
        return 1
    except discord.PrivilegedIntentsRequired:
        logger.error(
            "Enable the server members and message content intents of the "
            "application in the Discord developer portal"
        )
        return 1
    except (KeyboardInterrupt, asyncio.CancelledError):
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
