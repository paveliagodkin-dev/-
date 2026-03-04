"""
Aurora terminal UI — colours, prompts, formatting.
"""

import os
import sys
from typing import Any

try:
    import readline  # enables arrow keys / history on Linux/macOS
except ImportError:
    pass


# ANSI colour codes
class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    CYAN    = "\033[96m"
    PURPLE  = "\033[95m"
    BLUE    = "\033[94m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    RED     = "\033[91m"
    WHITE   = "\033[97m"
    GRAY    = "\033[90m"

    @staticmethod
    def supports_color() -> bool:
        return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


def _c(code: str, text: str) -> str:
    if C.supports_color():
        return f"{code}{text}{C.RESET}"
    return text


AURORA_LOGO = r"""
   ___   __  __ ____   ___  ____   _
  / _ | / / / // __ \ / _ \/ __ \ / |
 / __ |/ /_/ // /_/ // , _/ /_/ // /
/_/ |_|\____/ \____//_/|_|\____//_/
"""


class UI:
    PROMPT = _c(C.CYAN + C.BOLD, "you") + _c(C.GRAY, " › ")
    AURORA_PREFIX = _c(C.PURPLE + C.BOLD, "Aurora") + _c(C.GRAY, " › ")

    def print_welcome(self):
        width = min(os.get_terminal_size().columns, 80) if hasattr(os, "get_terminal_size") else 80
        logo_colored = _c(C.CYAN + C.BOLD, AURORA_LOGO)
        print(logo_colored)
        print(_c(C.DIM, "─" * width))
        print(_c(C.PURPLE, "  Aurora Agent") + _c(C.GRAY, " · powered by Claude · standalone edition"))
        print(_c(C.DIM, "  Type /help for commands, /exit to quit"))
        print(_c(C.DIM, "─" * width))
        print()

    def print_aurora(self, text: str, thinking: bool = False):
        prefix = self.AURORA_PREFIX
        if thinking:
            prefix = _c(C.BLUE + C.BOLD, "Aurora") + _c(C.GRAY, " · thinking › ")
        print(f"\n{prefix}{_c(C.WHITE, text)}\n")

    def print_tool_call(self, name: str, inputs: dict[str, Any]):
        args_str = ", ".join(f"{k}={repr(v)[:60]}" for k, v in inputs.items())
        label = _c(C.YELLOW + C.BOLD, f"  ⚡ {name}")
        args  = _c(C.GRAY, f"({args_str})")
        print(f"{label}{args}")

    def print_tool_result(self, result: str):
        preview = result[:300] + ("…" if len(result) > 300 else "")
        for line in preview.splitlines():
            print(_c(C.DIM, f"     {line}"))

    def print_error(self, message: str):
        print(f"\n{_c(C.RED + C.BOLD, '  ✗ Error:')} {_c(C.RED, message)}\n")

    def print_goodbye(self):
        print(_c(C.CYAN, "\n  Goodbye! Aurora signing off. ✨\n"))

    def print_cleared(self):
        print(_c(C.GREEN, "  ✓ Conversation history cleared.\n"))

    def print_help(self):
        cmds = [
            ("/clear", "Clear conversation history"),
            ("/exit ", "Exit Aurora"),
            ("/help ", "Show this help"),
        ]
        print(_c(C.BOLD, "\n  Commands:"))
        for cmd, desc in cmds:
            print(f"  {_c(C.CYAN, cmd)}  {_c(C.GRAY, desc)}")
        print(_c(C.BOLD, "\n  Tools available:"))
        tools = [
            ("read_file",      "Read a file"),
            ("write_file",     "Write a file"),
            ("list_directory", "List a directory"),
            ("run_command",    "Run a shell command"),
            ("web_search",     "Search the web (DuckDuckGo)"),
        ]
        for tool, desc in tools:
            print(f"  {_c(C.YELLOW, tool)}  {_c(C.GRAY, desc)}")
        print()

    def get_input(self) -> str:
        try:
            return input(f"\n{self.PROMPT}")
        except UnicodeDecodeError:
            return ""
