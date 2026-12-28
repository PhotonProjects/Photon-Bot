"""One short line in the welcome channel when a member joins or leaves."""

import logging
from typing import List
from dataclasses import dataclass
import discord

from config import CONFIG, Channels

class LogError(RuntimeError):
    """Raised when required log template is missing or invalid."""

logger = logging.getLogger("photon.logs")

async def _add_log(guild: discord.Guild, type: str, values: List[str] = [], **kwargs) -> None:
    channel = guild.get_channel(CONFIG.channels[Channels.LOGS])
    if not isinstance(channel, discord.TextChannel):
        logger.error("Log channel %s not found", CONFIG.channels[Channels.LOGS])
        return
    try:
        log = CONFIG.logs.get(type)
        if not log: raise LogError(f"Log template '{type}' wasn't found.")

        await channel.send(embed=discord.Embed(
            color=CONFIG.colors[log.color],
            title=f"{CONFIG.emojis[log.emoji]} {log.title}",
            description=log.description.format(values)
        ), **kwargs)
    except LogError as error:
        logger.warning("Could not post in the log channel: %s", error)
    except discord.HTTPException as error:
        logger.warning("Could not post in the log channel: %s", error)
