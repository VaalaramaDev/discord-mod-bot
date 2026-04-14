"""Environment-backed configuration for the Discord moderation bot."""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID", "0"))
DB_PATH = os.getenv("DB_PATH", "data/modbot.db")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
