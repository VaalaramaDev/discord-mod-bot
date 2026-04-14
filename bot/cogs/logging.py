"""Moderation logging cog and guild log-channel configuration."""

from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from bot.database import queries
from bot.utils import format_timestamp_utc, mod_embed, send_ephemeral_error


class LoggingCog(commands.Cog):
    """Handle moderation action persistence and log-channel fan-out."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    async def log_action(
        self,
        guild: discord.Guild,
        action: str,
        moderator: discord.abc.User,
        target: discord.abc.User,
        reason: str | None = None,
        extra: str | None = None,
    ) -> None:
        """Persist a moderation action and mirror it to the configured log channel."""
        queries.add_mod_log(
            guild_id=guild.id,
            action=action,
            moderator_id=moderator.id,
            target_id=target.id,
            reason=reason,
            extra=extra,
        )

        log_channel_id = queries.get_log_channel_id(guild.id)
        if log_channel_id is None:
            return

        channel = guild.get_channel(log_channel_id)
        if not isinstance(channel, discord.TextChannel):
            return

        lines = [
            f"User: {target.mention} (ID: {target.id})",
            f"Reason: {reason or 'No reason provided'}",
            f"Moderator: {moderator.mention}",
            f"Time: {format_timestamp_utc(discord.utils.utcnow())}",
        ]
        if extra:
            lines.insert(2, f"Details: {extra}")

        embed = mod_embed(
            title=f"{self._emoji_for_action(action)} {action.upper()}",
            description="\n".join(lines),
            color=self._color_for_action(action),
        )
        await channel.send(embed=embed)

    @app_commands.command(name="setlogchannel", description="Set the moderation log channel")
    @app_commands.describe(channel="The channel where moderation actions should be logged")
    async def set_log_channel(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel,
    ) -> None:
        """Set the guild's moderation log channel."""
        if interaction.guild is None:
            await send_ephemeral_error(
                interaction,
                "This command can only be used inside a server.",
                title="Invalid Context",
            )
            return

        member = interaction.user if isinstance(interaction.user, discord.Member) else None
        if member is None or not member.guild_permissions.administrator:
            await send_ephemeral_error(
                interaction,
                'You need "Administrator" permission to use this command.',
            )
            return

        permissions = channel.permissions_for(interaction.guild.me)
        if not permissions.send_messages or not permissions.embed_links:
            await send_ephemeral_error(
                interaction,
                "I need Send Messages and Embed Links in that channel.",
                title="Missing Bot Permissions",
            )
            return

        queries.set_log_channel(interaction.guild.id, channel.id)
        embed = mod_embed(
            title="✅ Log Channel Set",
            description=f"Moderation logs will now be sent to {channel.mention}.",
            color=discord.Color.green(),
            moderator=interaction.user,
        )
        await interaction.response.send_message(embed=embed)

    @staticmethod
    def _emoji_for_action(action: str) -> str:
        mapping = {
            "ban": "🔨",
            "kick": "👢",
            "warn": "⚠️",
            "clearwarns": "✅",
            "timeout": "⏳",
        }
        return mapping.get(action.lower(), "📜")

    @staticmethod
    def _color_for_action(action: str) -> discord.Color:
        mapping = {
            "ban": discord.Color.red(),
            "kick": discord.Color.red(),
            "warn": discord.Color.orange(),
            "timeout": discord.Color.orange(),
            "clearwarns": discord.Color.green(),
        }
        return mapping.get(action.lower(), discord.Color.blue())


async def setup(bot: commands.Bot) -> None:
    """Load the logging cog."""
    await bot.add_cog(LoggingCog(bot))
