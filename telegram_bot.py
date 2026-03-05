"""
Aurora Telegram Bot — wraps the Aurora agent for mobile use.

Usage:
    export ANTHROPIC_API_KEY=sk-ant-...
    export TELEGRAM_BOT_TOKEN=123456:ABC...
    python telegram_bot.py
"""

import asyncio
import logging
import os
import sys
from typing import Any

from telegram import Update
from telegram.constants import ChatAction, ParseMode
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

import anthropic
from aurora.tools import TOOLS, execute_tool

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("aurora-bot")

MODEL = "claude-opus-4-6"
SYSTEM_PROMPT = """You are Aurora — a highly capable AI agent running as a Telegram assistant.

You have access to tools that let you interact with the server's file system:
- Read and write files
- Execute shell commands
- Search the web (via DuckDuckGo)
- List directory contents

Be concise, helpful, and proactive. When given a task, think step by step and use tools when needed.
Speak in the same language as the user. Format responses using Markdown when it helps readability.
"""

# Per-user conversation history
user_sessions: dict[int, list[dict[str, Any]]] = {}


def get_history(user_id: int) -> list[dict[str, Any]]:
    return user_sessions.setdefault(user_id, [])


def clear_history(user_id: int):
    user_sessions[user_id] = []


async def run_agent(client: anthropic.Anthropic, history: list, send_status) -> str:
    """Agentic loop — returns final text response."""
    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=8096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=history,
        )

        text_parts = []
        tool_calls = []
        for block in response.content:
            if block.type == "text":
                text_parts.append(block.text)
            elif block.type == "tool_use":
                tool_calls.append(block)

        history.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "tool_use":
            tool_results = []
            for tc in tool_calls:
                await send_status(f"Using tool: `{tc.name}`...")
                result = execute_tool(tc.name, tc.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tc.id,
                    "content": str(result),
                })
            history.append({"role": "user", "content": tool_results})
            continue

        return " ".join(text_parts)


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------

async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Hi! I'm *Aurora* — your AI agent.\n\n"
        "I can read/write files, run commands, and search the web on the server.\n\n"
        "Commands:\n"
        "• /clear — clear conversation history\n"
        "• /help — show this message\n\n"
        "Just send me a message to get started!",
        parse_mode=ParseMode.MARKDOWN,
    )


async def cmd_clear(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    clear_history(update.effective_user.id)
    await update.message.reply_text("✅ Conversation history cleared.")


async def cmd_help(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await cmd_start(update, ctx)


async def handle_message(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text.strip()
    if not text:
        return

    client: anthropic.Anthropic = ctx.bot_data["client"]
    history = get_history(user.id)
    history.append({"role": "user", "content": text})

    # Show "typing…" while working
    await ctx.bot.send_chat_action(update.effective_chat.id, ChatAction.TYPING)

    # Status updater — sends ephemeral status messages
    status_msg = None

    async def send_status(msg: str):
        nonlocal status_msg
        try:
            if status_msg:
                await status_msg.edit_text(f"⚡ {msg}", parse_mode=ParseMode.MARKDOWN)
            else:
                status_msg = await update.message.reply_text(
                    f"⚡ {msg}", parse_mode=ParseMode.MARKDOWN
                )
        except Exception:
            pass

    try:
        response_text = await asyncio.to_thread(run_agent_sync, client, history, send_status)

        # Delete status message if present
        if status_msg:
            try:
                await status_msg.delete()
            except Exception:
                pass

        # Split long messages (Telegram limit = 4096 chars)
        for chunk in _split(response_text, 4000):
            await update.message.reply_text(chunk, parse_mode=ParseMode.MARKDOWN)

    except anthropic.APIError as e:
        await update.message.reply_text(f"❌ API error: {e}")
    except Exception as e:
        logger.exception("Unexpected error")
        await update.message.reply_text(f"❌ Error: {e}")


def run_agent_sync(client, history, send_status_coro):
    """Run the async agent loop synchronously (called from thread)."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    async def _run():
        while True:
            response = client.messages.create(
                model=MODEL,
                max_tokens=8096,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=history,
            )
            text_parts = []
            tool_calls = []
            for block in response.content:
                if block.type == "text":
                    text_parts.append(block.text)
                elif block.type == "tool_use":
                    tool_calls.append(block)

            history.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "tool_use":
                tool_results = []
                for tc in tool_calls:
                    await send_status_coro(f"Using tool: `{tc.name}`...")
                    result = execute_tool(tc.name, tc.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tc.id,
                        "content": str(result),
                    })
                history.append({"role": "user", "content": tool_results})
                continue

            return " ".join(text_parts)

    try:
        return loop.run_until_complete(_run())
    finally:
        loop.close()


def _split(text: str, size: int) -> list[str]:
    if len(text) <= size:
        return [text]
    chunks = []
    while text:
        chunks.append(text[:size])
        text = text[size:]
    return chunks


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")

    if not api_key:
        sys.exit("Error: ANTHROPIC_API_KEY is not set.")
    if not bot_token:
        sys.exit("Error: TELEGRAM_BOT_TOKEN is not set.")

    client = anthropic.Anthropic(api_key=api_key)

    app = Application.builder().token(bot_token).build()
    app.bot_data["client"] = client

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("clear", cmd_clear))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Aurora Telegram Bot started. Press Ctrl+C to stop.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
