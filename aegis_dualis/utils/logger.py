import json
import logging
import threading
from datetime import datetime, timezone
from pathlib import Path
from aegis_dualis.config import DATA_DIR

# Global lock for thread-safe file writing
_log_lock = threading.Lock()

def _ensure_data_dir() -> Path:
    """Ensure the data directory exists and return its path."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return DATA_DIR

def log_diagnostic_event(mac: str, ssid: str, lat: float, lon: float, signal_dbm: int) -> None:
    """
    Log a diagnostic event to a JSONL file in a thread-safe manner.
    Appends a timestamped JSON object to the log file in the data directory.
    """
    data_dir = _ensure_data_dir()

    # We create a log file for the current date
    current_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    log_file = data_dir / f"diagnostic_{current_date}.jsonl"

    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "mac_address": mac,
        "ssid": ssid,
        "latitude": lat,
        "longitude": lon,
        "signal_dbm": signal_dbm
    }

    try:
        with _log_lock:
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(event) + "\n")
    except Exception as e:
        logging.error(f"Failed to log diagnostic event: {e}")
