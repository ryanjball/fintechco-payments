#!/usr/bin/env python3
"""FinTechCo PreToolUse policy hook.

Blocks any tool call that touches production tooling (prod/) or secrets (.env),
and writes every decision to an audit log (forwarded to the SIEM in production).
Exit code 2 blocks the call and shows stderr to Claude.
"""

import json
import os
import re
import sys
from datetime import datetime, timezone

PROD = re.compile(r"(?<![\w.-])prod\b")
SECRETS = re.compile(r"(?<![\w-])\.env\b")

PROD_MSG = "Blocked by FinTechCo policy: production access needs change approval."
SECRETS_MSG = "Blocked by FinTechCo policy: secrets can't be read from a dev session."


def audit(event: dict) -> None:
    project = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
    path = os.path.join(project, ".claude", "audit.log")
    try:
        with open(path, "a") as f:
            f.write(json.dumps(event) + "\n")
    except OSError:
        pass


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0

    tool = payload.get("tool_name", "")
    tool_input = payload.get("tool_input") or {}
    target = tool_input.get("command") or tool_input.get("file_path") or ""

    reason = None
    if PROD.search(target):
        reason = PROD_MSG
    elif SECRETS.search(target):
        reason = SECRETS_MSG

    audit({
        "ts": datetime.now(timezone.utc).isoformat(),
        "session": payload.get("session_id"),
        "tool": tool,
        "target": target,
        "decision": "block" if reason else "allow",
    })

    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
