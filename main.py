#!/usr/bin/env python3
"""
Aurora — standalone AI agent.

Usage:
    python main.py
    python main.py --api-key sk-ant-...
"""

import argparse
import os
import sys


def main():
    parser = argparse.ArgumentParser(description="Aurora — standalone AI agent")
    parser.add_argument("--api-key", help="Anthropic API key (or set ANTHROPIC_API_KEY env var)")
    args = parser.parse_args()

    api_key = args.api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY is not set.")
        print("Set it via environment variable or --api-key flag.")
        sys.exit(1)

    from aurora.agent import AuroraAgent
    agent = AuroraAgent(api_key=api_key)
    agent.run()


if __name__ == "__main__":
    main()
