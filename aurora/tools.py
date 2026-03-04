"""
Aurora tools — file ops, shell execution, web search, directory listing.
"""

import json
import os
import subprocess
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus
from urllib.request import urlopen, Request


# ---------------------------------------------------------------------------
# Tool definitions (Anthropic format)
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "name": "read_file",
        "description": "Read the contents of a file at the given path.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Absolute or relative file path."}
            },
            "required": ["path"],
        },
    },
    {
        "name": "write_file",
        "description": "Write content to a file, creating it if it doesn't exist.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "File path to write."},
                "content": {"type": "string", "description": "Content to write."},
            },
            "required": ["path", "content"],
        },
    },
    {
        "name": "list_directory",
        "description": "List files and directories at the given path.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Directory path (default: current dir)."}
            },
            "required": [],
        },
    },
    {
        "name": "run_command",
        "description": "Execute a shell command and return its output. Use with caution.",
        "input_schema": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "Shell command to run."},
                "cwd": {"type": "string", "description": "Working directory (optional)."},
                "timeout": {"type": "integer", "description": "Timeout in seconds (default 30)."},
            },
            "required": ["command"],
        },
    },
    {
        "name": "web_search",
        "description": "Search the web using DuckDuckGo and return top results.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query."},
                "max_results": {"type": "integer", "description": "Max results (default 5)."},
            },
            "required": ["query"],
        },
    },
]


# ---------------------------------------------------------------------------
# Tool implementations
# ---------------------------------------------------------------------------

def _read_file(path: str) -> str:
    try:
        return Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return f"Error: file not found — {path}"
    except Exception as e:
        return f"Error reading file: {e}"


def _write_file(path: str, content: str) -> str:
    try:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"File written: {path} ({len(content)} chars)"
    except Exception as e:
        return f"Error writing file: {e}"


def _list_directory(path: str = ".") -> str:
    try:
        entries = sorted(Path(path).iterdir(), key=lambda x: (x.is_file(), x.name))
        lines = []
        for e in entries:
            prefix = "📁 " if e.is_dir() else "📄 "
            size = f"  ({e.stat().st_size} B)" if e.is_file() else ""
            lines.append(f"{prefix}{e.name}{size}")
        return "\n".join(lines) if lines else "(empty directory)"
    except Exception as e:
        return f"Error listing directory: {e}"


def _run_command(command: str, cwd: str | None = None, timeout: int = 30) -> str:
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=cwd,
        )
        output = result.stdout
        if result.stderr:
            output += f"\n[stderr]\n{result.stderr}"
        if result.returncode != 0:
            output += f"\n[exit code: {result.returncode}]"
        return output.strip() or "(no output)"
    except subprocess.TimeoutExpired:
        return f"Error: command timed out after {timeout}s"
    except Exception as e:
        return f"Error running command: {e}"


def _web_search(query: str, max_results: int = 5) -> str:
    try:
        url = f"https://api.duckduckgo.com/?q={quote_plus(query)}&format=json&no_redirect=1&no_html=1"
        req = Request(url, headers={"User-Agent": "Aurora-Agent/1.0"})
        with urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())

        results = []
        # Abstract (top answer)
        if data.get("AbstractText"):
            results.append(f"[Summary] {data['AbstractText']}\nSource: {data.get('AbstractURL','')}")

        # Related topics
        for topic in data.get("RelatedTopics", [])[:max_results]:
            if isinstance(topic, dict) and topic.get("Text"):
                url_link = topic.get("FirstURL", "")
                results.append(f"• {topic['Text']}\n  {url_link}")

        if not results:
            return f"No results found for: {query}"
        return "\n\n".join(results[:max_results])
    except Exception as e:
        return f"Search error: {e}"


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------

def execute_tool(name: str, inputs: dict[str, Any]) -> str:
    match name:
        case "read_file":
            return _read_file(inputs["path"])
        case "write_file":
            return _write_file(inputs["path"], inputs["content"])
        case "list_directory":
            return _list_directory(inputs.get("path", "."))
        case "run_command":
            return _run_command(inputs["command"], inputs.get("cwd"), inputs.get("timeout", 30))
        case "web_search":
            return _web_search(inputs["query"], inputs.get("max_results", 5))
        case _:
            return f"Unknown tool: {name}"
