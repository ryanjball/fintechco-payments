#!/usr/bin/env python3
"""FinTechCo audit hook.

Records each prompt and each test run in the audit log, next to the
policy decisions written by block_prod.py (forwarded to the SIEM in production).
Never blocks anything.
"""

import json
import os
import re
import sys
from datetime import datetime, timezone


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0

    event = payload.get("hook_event_name")
    record = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "session": payload.get("session_id"),
        "mode": payload.get("permission_mode"),
    }

    if event == "UserPromptSubmit":
        record.update(tool="Prompt", target=(payload.get("prompt") or "")[:300], decision="prompt")
    elif event == "PostToolUse":
        command = (payload.get("tool_input") or {}).get("command", "")
        if "pytest" not in command:
            return 0
        output = json.dumps(payload.get("tool_response"))
        failed = re.search(r"(\d+) (?:failed|errors?)\b", output)
        passed = re.search(r"(\d+) passed", output)
        summary = ", ".join(m.group(0) for m in (failed, passed) if m) or "ran"
        record.update(tool="Tests", target=summary, decision="fail" if failed else "pass")
    else:
        return 0

    path = os.path.join(os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd()), ".claude", "audit.log")
    try:
        with open(path, "a") as f:
            f.write(json.dumps(record) + "\n")
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
