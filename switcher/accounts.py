"""Account profiles: labels, emails and priority only. Never secrets."""
from .storage import SwitchError, home, read_json, write_json

ALLOWED = {"label", "email", "priority", "authorized"}


def config_path():
    return home() / "accounts.json"


def validate(data) -> list:
    if not isinstance(data, dict) or not isinstance(data.get("accounts"), list):
        raise SwitchError('Config must look like {"accounts": [...]}')
    if not data["accounts"]:
        raise SwitchError("No accounts configured")
    labels, emails = set(), set()
    for item in data["accounts"]:
        if not isinstance(item, dict):
            raise SwitchError("Each account must be an object")
        extra = set(item) - ALLOWED
        if extra:
            raise SwitchError(
                f"Unsupported field(s): {', '.join(sorted(extra))}. "
                "Never put passwords, cookies or tokens in this file."
            )
        label, email, priority = item.get("label"), item.get("email"), item.get("priority")
        if not isinstance(label, str) or not label.strip():
            raise SwitchError("Each account needs a label")
        if not isinstance(email, str) or "@" not in email:
            raise SwitchError(f"Account '{label}' needs a valid email")
        if type(priority) is not int:
            raise SwitchError(f"Account '{label}' needs a whole-number priority")
        if label.lower() in labels or email.lower() in emails:
            raise SwitchError(f"Duplicate account: {label}")
        labels.add(label.lower())
        emails.add(email.lower())
    return sorted(data["accounts"], key=lambda a: a["priority"])


def load() -> list:
    if not config_path().exists():
        raise SwitchError(f"No config yet. Run 'init', then edit {config_path()}")
    return validate(read_json(config_path()))


def find(accounts: list, label: str) -> dict:
    for account in accounts:
        if account["label"].lower() == label.lower():
            return account
    raise SwitchError(f"Unknown account label: {label}")


def next_account(accounts: list, active=None, unavailable=()):
    """Highest-priority authorized account that isn't active or unavailable."""
    skip = {label.lower() for label in unavailable}
    if active:
        skip.add(active.lower())
    for account in accounts:
        if account.get("authorized") is True and account["label"].lower() not in skip:
            return account
    return None


def init() -> bool:
    """Create a placeholder config. Accounts start unauthorized."""
    if config_path().exists():
        return False
    write_json(config_path(), {"accounts": [
        {"label": "Primary", "email": "first@example.com", "priority": 1, "authorized": False},
        {"label": "Backup", "email": "second@example.com", "priority": 2, "authorized": False},
    ]})
    return True
