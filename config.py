"""Environment configuration of the bot.

Every value is read once at import time from the environment, or from a `.env`
file sitting next to this module. Anything missing or malformed stops the bot
right away, with every offending variable named at once, rather than failing
later in the middle of a command.
"""

from yaml import BaseLoader
from typing_extensions import Dict, Annotated
import os
from pathlib import Path
from dataclasses import dataclass, field
from pathlib import Path
from enum import Enum
import yaml
from pydantic import TypeAdapter, BeforeValidator
import discord

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent

class Colors(str, Enum):
    PRIMARY = "primary"
    DANGER = "danger"

class LogTemplates(str, Enum):
    BETA_TESTING_APPLICATION_CLOSED = "beta_testing_application_closed"

class Emojis(str, Enum):
    RULE_BOOK_TITLE = "rule_book_title"
    PLUS = "plus"
    MINUS = "minus"
    X = "x"

class Channels(str, Enum):
    WELCOME = "welcome"
    LOGS = "logs"

class Categories(str, Enum):
    BETA = "beta"

class Roles(str, Enum):
    MAINTAINER = "maintainer"
    STAFF = "staff"

@dataclass
class Files:
    rules: str

    def __init__(self, rules: str):
        self.rules = Path(rules.format(ROOT))
        super().__init__()

@dataclass
class Log:
    color: str
    title: str
    emoji: Emojis
    description: str

# ---

def convert_hex(value: str) -> int:
    return int(value, 16)

@dataclass
class Config:
    main_guild: int
    files: Files
    emojis: Dict[Emojis, str] = field(default_factory=lambda: dict.fromkeys(Emojis, 0))
    channels: Dict[Channels, int] = field(default_factory=lambda: dict.fromkeys(Channels, 0))
    categories: Dict[Categories, int] = field(default_factory=lambda: dict.fromkeys(Categories, 0))
    roles: Dict[Roles, int] = field(default_factory=lambda: dict.fromkeys(Roles, 0))
    colors: Dict[Colors, Annotated[int, BeforeValidator(convert_hex)]] = field(default_factory=lambda: dict.fromkeys(Colors, 0))
    logs: Dict[LogTemplates, Log] = field(default_factory=lambda: dict.fromkeys(LogTemplates, 0))

class ConfigError(RuntimeError):
    """Raised when required environment variables are missing or invalid."""

_errors: list[str] = []

def _text(name: str) -> str:
    value = (os.getenv(name) or "").strip()
    if not value:
        _errors.append(f"{name} is missing")
    return value

# ---

load_dotenv(ROOT / ".env")

#: Bot token from the Discord developer portal.
TOKEN = _text("TOKEN")

#: Path to yml config file.
CONFIG_FILE = _text("CONFIG_FILE")

if _errors:
    raise ConfigError("; ".join(_errors))

# ---

with open(CONFIG_FILE, "r", encoding="UTF-8") as f:
    config_json = yaml.load(f, BaseLoader)

CONFIG = TypeAdapter(Config).validate_python(config_json)

print(CONFIG.colors[Colors.PRIMARY])