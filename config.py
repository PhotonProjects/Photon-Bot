"""Environment configuration of the bot.

Every value is read once at import time from the environment, or from a `.env`
file sitting next to this module. Anything missing or malformed stops the bot
right away, with every offending variable named at once, rather than failing
later in the middle of a command.
"""

import os
from pathlib import Path
import mashumaro.codecs.yaml as yaml_codec
from dataclasses import dataclass
from pathlib import Path
from typing import Dict

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent

@dataclass
class Emojis:
    rulebooktitle: str
    plus: str
    minus: str

@dataclass
class Channels:
    welcome: int

@dataclass
class Categories:
    beta: int

@dataclass
class Files:
    rules: str

    def __init__(self, rules: str):
        self.rules = Path(rules.format(ROOT))
        super().__init__()

@dataclass
class Colors:
    primary: int

# ---

@dataclass
class Roles:
    maintainer: int
    staff: int

@dataclass
class Config:
    main_guild: int
    emojis: Emojis
    channels: Channels
    categories: Categories
    roles: Roles
    colors: Colors
    files: Files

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
    config = yaml_codec.decode(f, Config)

CONFIG = config