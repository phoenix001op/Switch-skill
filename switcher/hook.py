"""Claude Code StopFailure hook: note where a limited session stopped.

Claude Code ignores this hook's output, so it only writes to disk.
"""
import json
import sys

from . import checkpoint
from .classify import USAGE_LIMIT, classify
from .storage import SwitchError


def handle(event: dict):
    if event.get("hook_event_name") != "StopFailure" or event.get("error") != "rate_limit":
        return None
    kind = classify(event.get("last_assistant_message", ""))
    if kind != USAGE_LIMIT:
        return None  # a temporary throttle is not a reason to pause
    changes = {
        "reason": event.get("last_assistant_message"),
        "session_id": event.get("session_id"),
        "cwd": event.get("cwd"),
        "transcript": event.get("transcript_path"),
    }
    try:
        old = checkpoint.load()
    except SwitchError:
        if checkpoint.path().exists():
            return None  # never overwrite a damaged checkpoint
        old = {}
    if not old.get("task"):
        changes["task"] = "Unrecorded task (resume the session below)"
    elif old.get("cwd") and old["cwd"] != event.get("cwd"):
        # A different project: keep the old one aside instead of mixing them.
        checkpoint.path().replace(checkpoint.path().with_name("checkpoint.previous.json"))
        changes["task"] = "Unrecorded task (resume the session below)"
    return checkpoint.save(**changes)


def main() -> int:
    try:
        event = json.load(sys.stdin)
        if isinstance(event, dict):
            handle(event)
    except (ValueError, OSError, SwitchError) as exc:
        print(f"switch-skill hook: {exc}", file=sys.stderr)
    return 0
