import json
import logging
from pathlib import Path

log = logging.getLogger(__name__)

STATE_FILE = Path("alerted_tokens.json")


def load_alerted() -> set:
    """Load previously alerted token addresses from disk."""
    if STATE_FILE.exists():
        try:
            with open(STATE_FILE, "r") as f:
                return set(json.load(f))
        except Exception as e:
            log.warning(f"[State] Could not load state file: {e}")
    return set()


def save_alerted(alerted_tokens: set):
    """Persist alerted token addresses to disk."""
    try:
        with open(STATE_FILE, "w") as f:
            json.dump(list(alerted_tokens), f)
    except Exception as e:
        log.error(f"[State] Could not save state file: {e}")
