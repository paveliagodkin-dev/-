# Aurora Agent

Standalone AI agent with tool use — runs entirely in your terminal.

## Features

- Powered by **Claude claude-opus-4-6** (Anthropic)
- Tool use: read/write files, run shell commands, search the web
- Conversation history in-session
- Colourful terminal UI

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set your API key
export ANTHROPIC_API_KEY=sk-ant-...

# 3. Run Aurora
python main.py
```

Or pass the key directly:

```bash
python main.py --api-key sk-ant-...
```

## Commands

| Command  | Description                 |
|----------|-----------------------------|
| `/clear` | Clear conversation history  |
| `/help`  | Show help                   |
| `/exit`  | Exit Aurora                 |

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
- `anthropic` Python SDK
