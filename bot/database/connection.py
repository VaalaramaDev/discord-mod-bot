"""SQLite connection and initialization helpers."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from config import DB_PATH


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection configured for row access by column name."""
    db_file = Path(DB_PATH)
    db_file.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_file)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    """Create database tables required by the moderation bot."""
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS warnings (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id        TEXT    NOT NULL,
                user_id         TEXT    NOT NULL,
                moderator_id    TEXT    NOT NULL,
                reason          TEXT    NOT NULL,
                created_at      TEXT    DEFAULT (datetime('now'))
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS mod_logs (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id        TEXT    NOT NULL,
                action          TEXT    NOT NULL,
                moderator_id    TEXT    NOT NULL,
                target_id       TEXT    NOT NULL,
                reason          TEXT,
                extra           TEXT,
                created_at      TEXT    DEFAULT (datetime('now'))
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS guild_settings (
                guild_id        TEXT    PRIMARY KEY,
                log_channel_id  TEXT    DEFAULT NULL
            )
            """
        )
        connection.commit()
