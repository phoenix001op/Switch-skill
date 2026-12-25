"""Local state directory and safe JSON reads and writes."""
import json
import os
import tempfile
from pathlib import Path


class SwitchError(Exception):
    """An error with a message meant for the user."""


def home() -> Path:
    return Path(os.environ.get("SWITCH_SKILL_HOME") or Path.home() / ".switch-skill")


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SwitchError(f"File not found: {path}") from None
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise SwitchError(f"Invalid JSON in {path}: {exc}") from None


def write_json(path: Path, data) -> None:
    """Write atomically so an interrupted save never leaves a half file."""
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
