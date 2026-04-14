"""Slash commands for active moderation actions."""

from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from bot.cogs.logging import LoggingCog
from bot.utils import (
    bot_has_permissions,
    ensure_moderatable,
    ensure_timeout_range,
    ensure_user_permissions,
    format_timestamp_utc,
    mod_embed,
    send_ephemeral_error,
    timeout_until,
)


class ModerationCog(commands.Cog):
    """Moderation slash commands for bans, kicks, and timeouts."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    def logging_cog(self) -> LoggingCog | None:
        """Return the logging cog if it is loaded."""
        cog = self.bot.get_cog("LoggingCog")
        return cog if isinstance(cog, LoggingCog) else None

    @app_commands.command(name="ban", description="Ban a user from the server")
    @app_commands.describe(user="The member to ban", reason="Reason for the ban")
    async def ban(
        self,
        interaction: discord.Interaction,
        user: discord.Member,
        reason: str | None = None,
    ) -> None:
        """Ban a guild member."""
        if not await ensure_user_permissions(interaction, "ban_members", "Ban Members"):
            return

        bot_ok, bot_message = bot_has_permissions(interaction, ban_members=True)
        if not bot_ok:
            await send_ephemeral_error(
                interaction,
                bot_message or "I lack permission to ban members.",
                title="Missing Bot Permissions",
            )
            return

        if not await ensure_moderatable(interaction, user):
            return

        await user.ban(reason=reason or f"Banned by {interaction.user}")
        embed = mod_embed(
            title="🔨 User Banned",
            description=(
                f"User: {user.mention} (ID: {user.id})\n"
                f"Reason: {reason or 'No reason provided'}"
            ),
            color=discord.Color.red(),
            moderator=interaction.user,
        )
        await interaction.response.send_message(embed=embed)

        logging_cog = self.logging_cog()
        if interaction.guild and logging_cog:
            await logging_cog.log_action(
                guild=interaction.guild,
                action="ban",
                moderator=interaction.user,
                target=user,
                reason=reason,
            )

    @app_commands.command(name="kick", description="Kick a user from the server")
    @app_commands.describe(user="The member to kick", reason="Reason for the kick")
    async def kick(
        self,
        interaction: discord.Interaction,
        user: discord.Member,
        reason: str | None = None,
    ) -> None:
        """Kick a guild member."""
        if not await ensure_user_permissions(interaction, "kick_members", "Kick Members"):
            return

        bot_ok, bot_message = bot_has_permissions(interaction, kick_members=True)
        if not bot_ok:
            await send_ephemeral_error(
                interaction,
                bot_message or "I lack permission to kick members.",
                title="Missing Bot Permissions",
            )
            return

        if not await ensure_moderatable(interaction, user):
            return

        await user.kick(reason=reason or f"Kicked by {interaction.user}")
        embed = mod_embed(
            title="👢 User Kicked",
            description=(
                f"User: {user.mention} (ID: {user.id})\n"
                f"Reason: {reason or 'No reason provided'}"
            ),
            color=discord.Color.red(),
            moderator=interaction.user,
        )
        await interaction.response.send_message(embed=embed)

        logging_cog = self.logging_cog()
        if interaction.guild and logging_cog:
            await logging_cog.log_action(
                guild=interaction.guild,
                action="kick",
                moderator=interaction.user,
                target=user,
                reason=reason,
            )

    @app_commands.command(name="timeout", description="Timeout a user")
    @app_commands.describe(
        user="The member to timeout",
        minutes="Timeout duration in minutes",
        reason="Reason for the timeout",
    )
    async def timeout(
        self,
        interaction: discord.Interaction,
        user: discord.Member,
        minutes: app_commands.Range[int, 1, 10080],
        reason: str | None = None,
    ) -> None:
        """Timeout a guild member for a bounded number of minutes."""
        if not await ensure_user_permissions(interaction, "moderate_members", "Moderate Members"):
            return

        bot_ok, bot_message = bot_has_permissions(interaction, moderate_members=True)
        if not bot_ok:
            await send_ephemeral_error(
                interaction,
                bot_message or "I lack permission to timeout members.",
                title="Missing Bot Permissions",
            )
            return

        if not await ensure_timeout_range(interaction, int(minutes)):
            return

        if not await ensure_moderatable(interaction, user):
            return

        until = timeout_until(int(minutes))
        await user.timeout(until, reason=reason or f"Timed out by {interaction.user}")
        embed = mod_embed(
            title="⏳ User Timed Out",
            description=(
                f"User: {user.mention}\n"
                f"Duration: {minutes} minutes\n"
                f"Reason: {reason or 'No reason provided'}\n"
                f"Until: {format_timestamp_utc(until)}"
            ),
            color=discord.Color.orange(),
            moderator=interaction.user,
        )
        await interaction.response.send_message(embed=embed)

        logging_cog = self.logging_cog()
        if interaction.guild and logging_cog:
            await logging_cog.log_action(
                guild=interaction.guild,
                action="timeout",
                moderator=interaction.user,
                target=user,
                reason=reason,
                extra=f"{minutes} minutes",
            )


async def setup(bot: commands.Bot) -> None:
    """Load the moderation cog."""
    await bot.add_cog(ModerationCog(bot))
