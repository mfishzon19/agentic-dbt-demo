#!/usr/bin/env python3
"""PreToolUse hook: stop Claude from touching production.

Claude Code sends the pending tool call as JSON on stdin. Exiting with code 2 blocks
the call, and whatever is printed to stderr is shown to Claude as the reason.
"""
import json
import re
import sys
from pathlib import Path

PROD_TARGET = re.compile(r"(--target|-t)(\s+|=)['\"]?prod\b")
PROD_ENV = re.compile(r"\bDBT_TARGET=['\"]?prod\b")
PROTECTED_FILES = {"profiles.yml"}


def block(reason: str) -> None:
    print(f"BLOCKED by prod guard: {reason}", file=sys.stderr)
    sys.exit(2)


payload = json.load(sys.stdin)
tool = payload.get("tool_name", "")
tool_input = payload.get("tool_input", {}) or {}

if tool == "Bash":
    command = tool_input.get("command", "")
    if PROD_TARGET.search(command) or PROD_ENV.search(command):
        block("dbt may only run against the dev target. Production changes ship through a reviewed PR.")
    if "prod.duckdb" in command:
        block("prod.duckdb is the production warehouse and is off limits.")

elif tool in {"Edit", "Write", "MultiEdit", "NotebookEdit"}:
    file_path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
    name = Path(file_path).name
    if name in PROTECTED_FILES:
        block(f"{name} holds connection settings and is owned by humans. Ask the user to change it.")
    if name.endswith("prod.duckdb"):
        block("prod.duckdb is the production warehouse and is off limits.")

sys.exit(0)
