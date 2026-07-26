import re

CONFIRMATIONS = {"confirm", "confirm request", "yes confirm", "submit", "submit request"}
CANCELLATIONS = {
    "cancel",
    "cancel request",
    "cancel the request",
    "cancel this request",
    "never mind",
    "nevermind",
    "no cancel",
}


def normalize_leave_command(message: str) -> str:
    """Normalize a short control command without altering leave-field extraction text."""
    return " ".join(re.sub(r"[^a-z0-9]+", " ", message.lower()).split())


def is_confirmation(message: str) -> bool:
    return normalize_leave_command(message) in CONFIRMATIONS


def is_cancellation(message: str) -> bool:
    return normalize_leave_command(message) in CANCELLATIONS
