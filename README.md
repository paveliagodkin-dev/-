# Aurora Agent

Standalone AI agent with tool use. Runs in terminal **or** as a Telegram bot.

Powered by **Claude claude-opus-4-6** (Anthropic).

## Features

- Tool use: read/write files, run shell commands, search the web (DuckDuckGo)
- Conversation history per session
- Terminal mode with colourful UI
- Telegram Bot mode for mobile use

---

## Terminal mode

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
python main.py
```

Terminal commands: `/clear`, `/help`, `/exit`

---

## Telegram Bot mode (mobile)

### 1. Create a bot via @BotFather

1. Open Telegram → search **@BotFather**
2. Send `/newbot`
3. Give it a name (e.g. `Aurora`) and a username (e.g. `my_aurora_bot`)
4. Copy the token: `123456789:ABCdef...`

### 2. Run the bot on your server

```bash
pip install -r requirements.txt

export ANTHROPIC_API_KEY=sk-ant-...
export TELEGRAM_BOT_TOKEN=123456789:ABCdef...

python telegram_bot.py
```

### 3. Open Telegram on your phone and chat with your bot

Send any message — Aurora will reply using Claude claude-opus-4-6 with full tool access.

Bot commands:
- `/start` — welcome message
- `/clear` — clear conversation history
- `/help` — show help

---

## Available Tools

| Tool             | Description                    |
|------------------|--------------------------------|
| `read_file`      | Read file contents             |
| `write_file`     | Write content to a file        |
| `list_directory` | List files in a directory      |
| `run_command`    | Execute a shell command        |
| `web_search`     | Search the web via DuckDuckGo  |

## Requirements

- Python 3.12+
- `anthropic` — Claude API SDK
- `python-telegram-bot` — Telegram integration (for bot mode)
