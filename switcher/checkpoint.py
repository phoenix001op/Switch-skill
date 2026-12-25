"""One local checkpoint of the current task."""
from datetime import datetime, timezone

from .storage import SwitchError, home, read_json, write_json

LISTS = ("instructions", "completed", "pending", "files")
TEXT = ("task", "current", "context", "reason")


def path():
    return home() / "checkpoint.json"


def load() -> dict:
    if not path().exists():
        raise SwitchError("No checkpoint saved")
    data = read_json(path())
    if not isinstance(data, dict):
        raise SwitchError(f"Checkpoint is damaged: {path()}")
    return data


def _write(data: dict) -> dict:
    data["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    write_json(path(), data)
    return data


def save(**changes) -> dict:
    """Merge the given fields into the checkpoint. A new task starts a fresh one."""
    data = load() if path().exists() else {}
    if changes.get("task") and data.get("task") not in (None, changes["task"]):
        data = {}
    for key, value in changes.items():
        if value is None:
            continue
        if key in LISTS:
            data[key] = list(value)
        elif key in TEXT or key in ("session_id", "cwd", "transcript", "active"):
            data[key] = value
        else:
            raise SwitchError(f"Unknown checkpoint field: {key}")
    if not data.get("task"):
        raise SwitchError("A checkpoint needs a task description")
    return _write(data)


def resume_as(label: str) -> dict:
    """Clear the pause reason and record the account in use."""
    data = load()
    data.pop("reason", None)
    data["active"] = label
    return _write(data)


def done(step: str) -> dict:
    """Move a step from pending to completed, once."""
    data = load()
    data["pending"] = [s for s in data.get("pending", []) if s != step]
    if step not in data.setdefault("completed", []):
        data["completed"].append(step)
    if data.get("current") == step:
        data.pop("current")
    return _write(data)


def delete() -> bool:
    if not path().exists():
        return False
    path().unlink()
    return True


def summary(data: dict) -> str:
    lines = [f"TASK: {data.get('task', '(not recorded)')}"]
    for key, title in (("reason", "PAUSED BECAUSE"), ("current", "CURRENT STEP"),
                       ("context", "CONTEXT"), ("cwd", "FOLDER"),
                       ("session_id", "SESSION"), ("updated", "SAVED")):
        if data.get(key):
            lines.append(f"{title}: {data[key]}")
    for key in LISTS:
        if data.get(key):
            lines.append(f"{key.upper()}:")
            lines += [f"  - {item}" for item in data[key]]
    return "\n".join(lines)
