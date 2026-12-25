"""Tell a usage cap apart from other errors. Unrecognised text stays 'unknown'."""
import re

USAGE_LIMIT = "usage_limit"
RATE_LIMIT = "temporary_rate_limit"
NETWORK = "network_or_service"
AUTH = "authentication"
CHALLENGE = "security_challenge"
UNKNOWN = "unknown"

# Order matters: the first match wins.
PATTERNS = [
    (CHALLENGE, r"captcha|verify (your|that you)|verification required|account (is )?on hold|suspicious activity"),
    (AUTH, r"authentication_(failed|error)|session (has )?expired|please (run /login|log ?in|sign ?in)|invalid api key|\b401\b"),
    (RATE_LIMIT, r"temporarily limiting requests|too many requests|rate limit(ed| reached| exceeded)|\b429\b"),
    (USAGE_LIMIT, r"(hit|reached) your (\w+ ){0,2}limit|usage limit reached|(session|weekly|opus) limit reached"),
    (NETWORK, r"network|connection (error|refused|reset)|timed? ?out|overloaded|server_error|\b5\d\d\b"),
]


def classify(message: str) -> str:
    text = (message or "").lower()
    for kind, pattern in PATTERNS:
        if re.search(pattern, text):
            return kind
    return UNKNOWN
