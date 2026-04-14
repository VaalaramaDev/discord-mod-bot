# 🛡️ Discord Moderation Bot

A feature-rich Discord moderation bot with slash commands, warning system, auto-ban, and audit logging. Built as a portfolio project demonstrating discord.py, SQLite persistence, and Docker deployment.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![discord.py](https://img.shields.io/badge/discord.py-2.3.2-5865F2)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED)
![License](https://img.shields.io/badge/license-MIT-green)

---

## Features

- Full slash command support (Discord app_commands)
- Warning system with SQLite persistence
- Auto-ban on 3rd warning
- Timeout (mute) with custom duration
- Mod action logging to a dedicated channel
- Permission checks — only authorized moderators can use commands
- Protected targets — cannot moderate admins or other moderators
- Rich Discord Embeds for all responses
- Per-guild settings (log channel)

---

## Commands

| Command                              | Description                     | Required Permission |
| ------------------------------------ | ------------------------------- | ------------------- |
| `/ban <user> [reason]`               | Ban a user from the server      | Ban Members         |
| `/kick <user> [reason]`              | Kick a user from the server     | Kick Members        |
| `/warn <user> <reason>`              | Add a warning (auto-ban at 3)   | Manage Messages     |
| `/timeout <user> <minutes> [reason]` | Timeout a user (1–10080 min)    | Moderate Members    |
| `/warnings <user>`                   | Show all warnings for a user    | Manage Messages     |
| `/clearwarns <user>`                 | Clear all warnings for a user   | Manage Messages     |
| `/modlogs`                           | Show last 10 moderation actions | Manage Messages     |
| `/setlogchannel <channel>`           | Set channel for mod logs        | Administrator       |

---

## Auto-ban System

When a user receives their **3rd warning**, the bot automatically:

1. Bans the user from the server
2. Logs the auto-ban with reason "Auto-ban: 3 warnings reached"
3. Sends notification to the mod log channel

---

## Tech Stack

| Layer         | Technology                        |
| ------------- | --------------------------------- |
| Language      | Python 3.11+                      |
| Bot framework | discord.py 2.3.2 (slash commands) |
| Database      | SQLite via built-in `sqlite3`     |
| Config        | python-dotenv                     |
| Deployment    | Docker + Docker Compose           |

---

## Project Structure

```
discord-mod-bot/
├── bot/
│   ├── cogs/
│   │   ├── moderation.py    # /ban, /kick, /warn, /timeout
│   │   ├── warnings.py      # /warnings, /clearwarns
│   │   └── logging.py       # auto-log to channel
│   ├── database/
│   │   ├── connection.py    # DB init
│   │   └── queries.py       # all SQL queries
│   └── utils.py             # embed helpers, permission checks
├── main.py                  # entry point
├── config.py                # env vars
├── requirements.txt
├── .env.example
├── Dockerfile
└── docker-compose.yml
```

---

## Quick Start (Local)

### 1. Create a Discord Application

1. Go to [discord.com/developers/applications](https://discord.com/developers/applications)
2. Click **New Application** → give it a name
3. Go to **Bot** section → **Add Bot**
4. Copy the **Token**
5. Enable all three **Privileged Gateway Intents**:
   - Presence Intent
   - Server Members Intent
   - Message Content Intent

### 2. Invite the bot to your server

1. Go to **OAuth2** → **URL Generator**
2. Select scopes: `bot` + `applications.commands`
3. Select permissions:
   - Kick Members, Ban Members
   - Manage Messages, Moderate Members
   - View Audit Log, View Channels
   - Send Messages, Read Message History
4. Open the generated URL → select your server → **Authorize**

### 3. Get your Guild ID

1. In Discord: Settings → Advanced → enable **Developer Mode**
2. Right-click your server → **Copy Server ID**

### 4. Clone and configure

```bash
git clone https://github.com/VaalaramaDev/discord-mod-bot.git
cd discord-mod-bot
cp .env.example .env
nano .env
```

```env
BOT_TOKEN=your_token_here
GUILD_ID=your_guild_id_here
DB_PATH=data/modbot.db
LOG_LEVEL=INFO
```

### 5. Run locally

```bash
python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
mkdir -p data
python main.py
```

### 6. Run with Docker

```bash
docker compose up -d --build
docker compose logs -f
```

You should see:

```
Synced slash commands to guild YOUR_GUILD_ID
Logged in as YourBot#1234
```

---

## Deployment on VPS

Tested on Ubuntu 24.04, Hetzner CX43. Runs alongside other bots — each in its own Docker container.

### Step 1 — Connect to server

```bash
ssh root@YOUR_SERVER_IP
```

### Step 2 — Install Docker (if not installed)

```bash
curl -fsSL https://get.docker.com | sh
docker --version && docker compose version
```

### Step 3 — Clone the repository

```bash
mkdir -p ~/projects
cd ~/projects
git clone https://github.com/VaalaramaDev/discord-mod-bot.git
cd discord-mod-bot
```

### Step 4 — Configure environment

```bash
cp .env.example .env
nano .env
```

Fill in `BOT_TOKEN` and `GUILD_ID`, save with `Ctrl+O` → `Enter` → `Ctrl+X`.

> ⚠️ Never commit `.env` to git. It is listed in `.gitignore`.

### Step 5 — Start the bot

```bash
docker compose up -d --build
docker compose logs -f
```

### Step 6 — Set up log channel

In your Discord server:

```
/setlogchannel #mod-logs
```

All moderation actions will now be logged to that channel automatically.

---

### Updating after code changes

```bash
# Local machine:
git add .
git commit -m "feat: your change"
git push

# VPS:
cd ~/projects/discord-mod-bot
git pull
docker compose up -d --build
```

---

### Useful commands

```bash
# Live logs
docker compose logs -f

# Stop/start
docker compose stop
docker compose start

# Shell inside container
docker compose exec bot bash

# Inspect database
docker compose exec bot sqlite3 data/modbot.db ".tables"
docker compose exec bot sqlite3 data/modbot.db "SELECT * FROM warnings;"
docker compose exec bot sqlite3 data/modbot.db "SELECT * FROM mod_logs;"
```

---

## Environment Variables

| Variable    | Default          | Description                         |
| ----------- | ---------------- | ----------------------------------- |
| `BOT_TOKEN` | required         | Token from Discord Developer Portal |
| `GUILD_ID`  | required         | Your Discord server ID              |
| `DB_PATH`   | `data/modbot.db` | SQLite database path                |
| `LOG_LEVEL` | `INFO`           | Logging level                       |

---

## Database Schema

### warnings

| Column         | Type    | Description                  |
| -------------- | ------- | ---------------------------- |
| `id`           | INTEGER | Primary key                  |
| `guild_id`     | TEXT    | Discord server ID            |
| `user_id`      | TEXT    | Warned user ID               |
| `moderator_id` | TEXT    | Moderator who issued warning |
| `reason`       | TEXT    | Warning reason               |
| `created_at`   | TEXT    | Timestamp (UTC)              |

### mod_logs

| Column         | Type    | Description                     |
| -------------- | ------- | ------------------------------- |
| `id`           | INTEGER | Primary key                     |
| `guild_id`     | TEXT    | Discord server ID               |
| `action`       | TEXT    | BAN / KICK / WARN / TIMEOUT     |
| `moderator_id` | TEXT    | Moderator ID                    |
| `target_id`    | TEXT    | Target user ID                  |
| `reason`       | TEXT    | Action reason                   |
| `extra`        | TEXT    | Additional info (e.g. duration) |
| `created_at`   | TEXT    | Timestamp (UTC)                 |

### guild_settings

| Column           | Type | Description             |
| ---------------- | ---- | ----------------------- |
| `guild_id`       | TEXT | Discord server ID (PK)  |
| `log_channel_id` | TEXT | Channel ID for mod logs |

---

## Security Notes

- Bot token never logged (`discord` logging set to WARNING)
- Permission checks on every command — unauthorized users get ephemeral error
- Protected targets — cannot moderate server admins or users with higher roles
- `.env` is gitignored

---

## License

MIT — free to use, modify, and distribute.
