"""Application entrypoint for the Discord moderation bot."""

from __future__ import annotations

import logging

import discord
from discord.ext import commands

from bot.database.connection import init_db
from config import BOT_TOKEN, GUILD_ID, LOG_LEVEL

logging.getLogger("discord").setLevel(logging.WARNING)
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


class ModerationBot(commands.Bot):
    """Discord bot that loads cogs and syncs slash commands to a target guild."""

    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.members = True
        intents.message_content = True
        intents.presences = True
        super().__init__(command_prefix="!", intents=intents)
        self.logger = logging.getLogger(__name__)

    async def setup_hook(self) -> None:
        """Initialize the database, load extensions, and sync the app command tree."""
        init_db()
        await self.load_extension("bot.cogs.moderation")
        await self.load_extension("bot.cogs.warnings")
        await self.load_extension("bot.cogs.logging")

        if GUILD_ID:
            guild = discord.Object(id=GUILD_ID)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
            self.logger.info("Synced slash commands to guild %s", GUILD_ID)
        else:
            await self.tree.sync()
            self.logger.info("Synced global slash commands")

    async def on_ready(self) -> None:
        """Log bot readiness."""
        if self.user is not None:
            self.logger.info("Logged in as %s", self.user)


def main() -> None:
    """Start the Discord bot."""
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is not configured. Set it in your .env file.")

    bot = ModerationBot()
    bot.run(BOT_TOKEN)


if __name__ == "__main__":
    main()
