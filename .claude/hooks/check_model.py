#!/usr/bin/env python3
"""PostToolUse hook: lint and build a dbt model right after Claude edits it.

- Edited a .sql file under models/: run sqlfluff on it, then
  `dbt build --select <model>` on the dev target (runs the model and its tests).
- Edited a .yml file under models/: run `dbt parse` to catch broken YAML or refs.

Exit code 2 sends the output back to Claude so it can fix the problem on its own.
Exit code 0 means everything passed and Claude carries on.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

MAX_LINES = 60

payload = json.load(sys.stdin)
file_path = (payload.get("tool_input", {}) or {}).get("file_path", "")
if not file_path:
    sys.exit(0)

project_dir = Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")).resolve()
path = Path(file_path)
if not path.is_absolute():
    path = project_dir / path
try:
    rel = path.resolve().relative_to(project_dir)
except ValueError:
    sys.exit(0)

if not rel.parts or rel.parts[0] != "models":
    sys.exit(0)


def run(cmd: list[str]) -> tuple[int, str]:
    try:
        result = subprocess.run(cmd, cwd=project_dir, capture_output=True, text=True, timeout=170)
    except FileNotFoundError:
        print(f"Hook could not find `{cmd[0]}`. Is the virtualenv active?", file=sys.stderr)
        sys.exit(1)  # non-blocking: shown to the user, not to Claude
    output = "\n".join((result.stdout + result.stderr).strip().splitlines()[-MAX_LINES:])
    return result.returncode, output


failures = []

if rel.suffix == ".sql":
    code, out = run(["sqlfluff", "lint", str(rel)])
    if code != 0:
        failures.append(f"sqlfluff lint {rel} failed:\n{out}")

    code, out = run(["dbt", "build", "--select", rel.stem, "--target", "dev"])
    if code != 0:
        failures.append(f"dbt build --select {rel.stem} failed:\n{out}")

elif rel.suffix in {".yml", ".yaml"}:
    code, out = run(["dbt", "parse", "--target", "dev"])
    if code != 0:
        failures.append(f"dbt parse failed after editing {rel}:\n{out}")

if failures:
    print("\n\n".join(failures), file=sys.stderr)
    print("\nFix the problems above, then edit the file again.", file=sys.stderr)
    sys.exit(2)

sys.exit(0)
