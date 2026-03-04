"""
Aurora Agent — core agent loop with tool use.
"""

import json
import os
import sys
from typing import Any

import anthropic

from aurora.tools import TOOLS, execute_tool
from aurora.ui import UI


MODEL = "claude-opus-4-6"
SYSTEM_PROMPT = """You are Aurora — a highly capable AI agent running as a standalone desktop assistant.

You have access to tools that let you interact with the user's system:
- Read and write files
- Execute shell commands
- Search the web (via DuckDuckGo)
- List directory contents

Be concise, helpful, and proactive. When given a task, think step by step and use tools when needed.
Speak in the same language as the user.
"""


class AuroraAgent:
    def __init__(self, api_key: str | None = None):
        self.client = anthropic.Anthropic(api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"))
        self.history: list[dict[str, Any]] = []
        self.ui = UI()

    def chat(self, user_input: str) -> str:
        self.history.append({"role": "user", "content": user_input})

        while True:
            response = self.client.messages.create(
                model=MODEL,
                max_tokens=8096,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=self.history,
            )

            # Collect text and tool_use blocks
            text_parts = []
            tool_calls = []

            for block in response.content:
                if block.type == "text":
                    text_parts.append(block.text)
                elif block.type == "tool_use":
                    tool_calls.append(block)

            # Append assistant message to history
            self.history.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "tool_use":
                # Show thinking text if present
                if text_parts:
                    self.ui.print_aurora(" ".join(text_parts), thinking=True)

                # Execute tools and collect results
                tool_results = []
                for tool_call in tool_calls:
                    self.ui.print_tool_call(tool_call.name, tool_call.input)
                    result = execute_tool(tool_call.name, tool_call.input)
                    self.ui.print_tool_result(result)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_call.id,
                        "content": str(result),
                    })

                self.history.append({"role": "user", "content": tool_results})
                # Continue loop for next response
                continue

            # Final response
            final_text = " ".join(text_parts)
            return final_text

    def run(self):
        self.ui.print_welcome()

        while True:
            try:
                user_input = self.ui.get_input()
            except (KeyboardInterrupt, EOFError):
                self.ui.print_goodbye()
                sys.exit(0)

            if not user_input.strip():
                continue

            if user_input.strip().lower() in ("/exit", "/quit", "exit", "quit"):
                self.ui.print_goodbye()
                sys.exit(0)

            if user_input.strip().lower() == "/clear":
                self.history.clear()
                self.ui.print_cleared()
                continue

            if user_input.strip().lower() == "/help":
                self.ui.print_help()
                continue

            try:
                response = self.chat(user_input)
                self.ui.print_aurora(response)
            except anthropic.APIError as e:
                self.ui.print_error(str(e))
            except Exception as e:
                self.ui.print_error(f"Unexpected error: {e}")
