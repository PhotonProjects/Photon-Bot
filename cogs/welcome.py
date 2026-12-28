"""One short line in the welcome channel when a member joins or leaves."""

import logging

import discord
from discord.ext import commands

from config import CONFIG

logger = logging.getLogger("photon.welcome")


class Welcome(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    async def _announce(self, guild: discord.Guild, message: str) -> None:
        channel = guild.get_channel(CONFIG.channels.welcome)
        if not isinstance(channel, discord.TextChannel):
            logger.error("Welcome channel %s not found", CONFIG.channels.welcome)
            return
        try:
            await channel.send(message)
        except discord.HTTPException as error:
            logger.warning("Could not post in the welcome channel: %s", error)

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member) -> None:
        await self._announce(member.guild, f"{CONFIG.emojis.plus} {member.mention} joined the server.")

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member) -> None:
        await self._announce(member.guild, f"{CONFIG.emojis.minus} **{member.name}** left the server.")


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Welcome(bot))
