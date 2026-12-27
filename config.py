"""Environment configuration of the bot.

Every value is read once at import time from the environment, or from a `.env`
file sitting next to this module. Anything missing or malformed stops the bot
right away, with every offending variable named at once, rather than failing
later in the middle of a command.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent

load_dotenv(ROOT / ".env")

_errors: list[str] = []


class ConfigError(RuntimeError):
    """Raised when required environment variables are missing or invalid."""


def _text(name: str) -> str:
    value = (os.getenv(name) or "").strip()
    if not value:
        _errors.append(f"{name} is missing")
    return value


def _snowflake(name: str) -> int:
    value = _text(name)
    if not value:
        return 0
    if not value.isdigit():
        _errors.append(f"{name} must be a Discord ID (digits only), got {value!r}")
        return 0
    return int(value)


#: Bot token from the Discord developer portal.
TOKEN = _text("TOKEN")

#: Guild the bot serves. Slash commands are registered on it, so they show up
#: right away instead of waiting for the global command cache.
GUILD_ID = _snowflake("GUILD_ID")

#: Role allowed to post the beta tester button and the rule embed.
STAFF_ROLE_ID = _snowflake("STAFF_ROLE_ID")

#: Role added to every beta tester ticket, and the only one that may close one.
MAINTAINER_ROLE_ID = _snowflake("MAINTAINER_ROLE_ID")

#: Category the beta tester tickets are created in.
BETA_CATEGORY_ID = _snowflake("BETA_CATEGORY_ID")

#: Channel the join and leave messages are sent to.
WELCOME_CHANNEL_ID = _snowflake("WELCOME_CHANNEL_ID")

#: File the rule embed is built from.
RULES_FILE = ROOT / "rules.md"

#: Photon purple, used by every embed.
COLOR = 0x8A38F5

if _errors:
    raise ConfigError("; ".join(_errors))
