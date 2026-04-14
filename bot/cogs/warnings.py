"""Slash commands for warning management and moderation history display."""

from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from bot.cogs.logging import LoggingCog
from bot.database import queries
from bot.utils import (
    bot_has_permissions,
    ensure_moderatable,
    ensure_user_permissions,
    mod_embed,
    parse_db_timestamp,
    send_ephemeral_error,
)


class WarningsCog(commands.Cog):
    """Warning storage, review, clearing, and moderation log display."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    def logging_cog(self) -> LoggingCog | None:
        """Return the logging cog if it is loaded."""
        cog = self.bot.get_cog("LoggingCog")
        return cog if isinstance(cog, LoggingCog) else None

    @app_commands.command(name="warn", description="Add a warning to a user")
    @app_commands.describe(user="The member to warn", reason="Reason for the warning")
    async def warn(
        self,
        interaction: discord.Interaction,
        user: discord.Member,
        reason: str,
    ) -> None:
        """Warn a member and auto-ban them after the third warning."""
        if interaction.guild is None:
            await send_ephemeral_error(
                interaction,
                "This command can only be used inside a server.",
                title="Invalid Context",
            )
            return

        if not await ensure_user_permissions(interaction, "manage_messages", "Manage Messages"):
            return

        if not await ensure_moderatable(interaction, user):
            return

        warning_id = queries.add_warning(
            guild_id=interaction.guild.id,
            user_id=user.id,
            moderator_id=interaction.user.id,
            reason=reason,
        )
        warning_rows = queries.get_warnings(interaction.guild.id, user.id)
        total_warnings = len(warning_rows)

        embed = mod_embed(
            title=f"⚠️ Warning Issued [warning #{warning_id}]",
            description=(
                f"User: {user.mention}\n"
                f"Reason: {reason}\n"
                f"Total warnings: {total_warnings}"
            ),
            color=discord.Color.orange(),
            moderator=interaction.user,
        )

        logging_cog = self.logging_cog()
        if logging_cog:
            await logging_cog.log_action(
                guild=interaction.guild,
                action="warn",
                moderator=interaction.user,
                target=user,
                reason=reason,
                extra=f"Warning #{warning_id}",
            )

        if total_warnings >= 3:
            bot_ok, bot_message = bot_has_permissions(interaction, ban_members=True)
            if bot_ok:
                await user.ban(reason="Auto-ban: 3 warnings reached")
                embed.description = (
                    f"{embed.description}\n\nAction: Auto-ban triggered after 3 warnings."
                )
                if logging_cog:
                    await logging_cog.log_action(
                        guild=interaction.guild,
                        action="ban",
                        moderator=interaction.user,
                        target=user,
                        reason="Auto-ban: 3 warnings reached",
                        extra="Triggered by warning threshold",
                    )
            else:
                embed.description = (
                    f"{embed.description}\n\nAction: Auto-ban failed because {bot_message}"
                )

        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="warnings", description="Show warnings for a user")
    @app_commands.describe(user="The member whose warnings should be shown")
    async def warnings(
        self,
        interaction: discord.Interaction,
        user: discord.Member,
    ) -> None:
        """Display all warnings for a guild member."""
        if interaction.guild is None:
            await send_ephemeral_error(
                interaction,
                "This command can only be used inside a server.",
                title="Invalid Context",
            )
            return

        if not await ensure_user_permissions(interaction, "manage_messages", "Manage Messages"):
            return

        warning_rows = queries.get_warnings(interaction.guild.id, user.id)
        if warning_rows:
            lines: list[str] = []
            for row in warning_rows:
                moderator = interaction.guild.get_member(int(row["moderator_id"]))
                moderator_name = moderator.display_name if moderator else f"User {row['moderator_id']}"
                created_at = parse_db_timestamp(row["created_at"]).strftime("%Y-%m-%d")
                lines.append(
                    f"#{row['id']} [{created_at}] {row['reason']} by {moderator_name}"
                )
            description = "\n".join(lines)
        else:
            description = "No warnings found for this user."

        embed = mod_embed(
            title=f"📋 Warnings for {user.display_name} {len(warning_rows)} total",
            description=description,
            color=discord.Color.blue(),
            moderator=interaction.user,
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="clearwarns", description="Clear all warnings for a user")
    @app_commands.describe(user="The member whose warnings should be cleared")
    async def clearwarns(
        self,
        interaction: discord.Interaction,
        user: discord.Member,
    ) -> None:
        """Remove all warnings for a guild member."""
        if interaction.guild is None:
            await send_ephemeral_error(
                interaction,
                "This command can only be used inside a server.",
                title="Invalid Context",
            )
            return

        if not await ensure_user_permissions(interaction, "manage_messages", "Manage Messages"):
            return

        cleared_count = queries.clear_warnings(interaction.guild.id, user.id)
        embed = mod_embed(
            title="✅ Warnings Cleared",
            description=(
                f"User: {user.mention}\n"
                f"Cleared: {cleared_count} warnings"
            ),
            color=discord.Color.green(),
            moderator=interaction.user,
        )
        await interaction.response.send_message(embed=embed)

        logging_cog = self.logging_cog()
        if logging_cog:
            await logging_cog.log_action(
                guild=interaction.guild,
                action="clearwarns",
                moderator=interaction.user,
                target=user,
                reason=f"Cleared {cleared_count} warnings",
            )

    @app_commands.command(name="modlogs", description="Show recent moderation actions")
    async def modlogs(self, interaction: discord.Interaction) -> None:
        """Display the most recent moderation actions for the guild."""
        if interaction.guild is None:
            await send_ephemeral_error(
                interaction,
                "This command can only be used inside a server.",
                title="Invalid Context",
            )
            return

        if not await ensure_user_permissions(interaction, "manage_messages", "Manage Messages"):
            return

        log_rows = queries.get_recent_mod_logs(interaction.guild.id, limit=10)
        if log_rows:
            lines: list[str] = []
            for row in log_rows:
                moderator = interaction.guild.get_member(int(row["moderator_id"]))
                moderator_name = moderator.display_name if moderator else f"User {row['moderator_id']}"
                target = interaction.guild.get_member(int(row["target_id"]))
                target_label = target.mention if target else f"<@{row['target_id']}>"
                created_at = parse_db_timestamp(row["created_at"]).strftime("%b %d")
                reason = row["reason"] or "No reason"
                lines.append(
                    f"{row['action'].upper()} {target_label} {reason} by {moderator_name} [{created_at}]"
                )
            description = "\n".join(lines)
        else:
            description = "No moderation actions have been logged yet."

        embed = mod_embed(
            title="📜 Recent Mod Actions last 10",
            description=description,
            color=discord.Color.blue(),
            moderator=interaction.user,
        )
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot) -> None:
    """Load the warnings cog."""
    await bot.add_cog(WarningsCog(bot))
