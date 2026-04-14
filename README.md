# Discord Moderation Bot

Portfolio project #03: a Discord moderation bot built with `discord.py` slash commands, SQLite persistence, and Docker support.

## Features

- Slash commands with guild sync support
- Moderation actions: `/ban`, `/kick`, `/warn`, `/timeout`
- Warning management: `/warnings`, `/clearwarns`
- Audit history: `/modlogs`
- Configurable moderation log channel via `/setlogchannel`
- SQLite persistence for warnings, moderation logs, and guild settings
- Auto-ban when a user reaches 3 warnings

## Setup

1. Create and activate a Python 3.11 virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and fill in your bot token and guild id.
4. Run the bot:

```bash
python main.py
```

## Docker

```bash
docker compose up --build -d
```
