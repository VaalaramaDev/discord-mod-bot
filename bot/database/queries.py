"""Database query helpers for warnings, moderation logs, and guild settings."""

from __future__ import annotations

from typing import Any

from bot.database.connection import get_connection


def add_warning(guild_id: int, user_id: int, moderator_id: int, reason: str) -> int:
    """Insert a warning and return its database id."""
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO warnings (guild_id, user_id, moderator_id, reason)
            VALUES (?, ?, ?, ?)
            """,
            (str(guild_id), str(user_id), str(moderator_id), reason),
        )
        connection.commit()
        return int(cursor.lastrowid)


def get_warnings(guild_id: int, user_id: int) -> list[dict[str, Any]]:
    """Return all warnings for a guild member ordered by creation time."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, guild_id, user_id, moderator_id, reason, created_at
            FROM warnings
            WHERE guild_id = ? AND user_id = ?
            ORDER BY id ASC
            """,
            (str(guild_id), str(user_id)),
        ).fetchall()
    return [dict(row) for row in rows]


def clear_warnings(guild_id: int, user_id: int) -> int:
    """Delete all warnings for a guild member and return the deleted count."""
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            DELETE FROM warnings
            WHERE guild_id = ? AND user_id = ?
            """,
            (str(guild_id), str(user_id)),
        )
        deleted = cursor.rowcount
        connection.commit()
        return deleted


def add_mod_log(
    guild_id: int,
    action: str,
    moderator_id: int,
    target_id: int,
    reason: str | None = None,
    extra: str | None = None,
) -> int:
    """Insert a moderation log entry and return its database id."""
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO mod_logs (guild_id, action, moderator_id, target_id, reason, extra)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (str(guild_id), action, str(moderator_id), str(target_id), reason, extra),
        )
        connection.commit()
        return int(cursor.lastrowid)


def get_recent_mod_logs(guild_id: int, limit: int = 10) -> list[dict[str, Any]]:
    """Return recent moderation log entries for a guild."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, guild_id, action, moderator_id, target_id, reason, extra, created_at
            FROM mod_logs
            WHERE guild_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (str(guild_id), limit),
        ).fetchall()
    return [dict(row) for row in rows]


def set_log_channel(guild_id: int, channel_id: int) -> None:
    """Upsert the configured moderation log channel for a guild."""
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO guild_settings (guild_id, log_channel_id)
            VALUES (?, ?)
            ON CONFLICT(guild_id)
            DO UPDATE SET log_channel_id = excluded.log_channel_id
            """,
            (str(guild_id), str(channel_id)),
        )
        connection.commit()


def get_log_channel_id(guild_id: int) -> int | None:
    """Return the configured log channel id for a guild if one exists."""
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT log_channel_id
            FROM guild_settings
            WHERE guild_id = ?
            """,
            (str(guild_id),),
        ).fetchone()
    if not row or not row["log_channel_id"]:
        return None
    return int(row["log_channel_id"])
