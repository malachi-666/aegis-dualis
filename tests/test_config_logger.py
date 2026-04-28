from aegis_dualis.config import Config, DATA_DIR
from aegis_dualis.utils.logger import log_diagnostic_event
import os
from pathlib import Path
from datetime import datetime, timezone
import json

def test_config_load():
    config = Config.load()
    assert isinstance(config.target_oui_prefixes, list)
    assert isinstance(config.audit_ssids, list)
    assert len(config.target_oui_prefixes) > 0
    assert len(config.audit_ssids) > 0

def test_logger():
    # Test logging a diagnostic event
    mac = "00:25:96:FF:EE:DD"
    ssid = "Test_Node"
    lat = 37.7749
    lon = -122.4194
    signal_dbm = -50

    log_diagnostic_event(mac, ssid, lat, lon, signal_dbm)

    current_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    log_file = DATA_DIR / f"diagnostic_{current_date}.jsonl"

    assert log_file.exists()

    with open(log_file, "r") as f:
        lines = f.readlines()
        assert len(lines) > 0
        last_event = json.loads(lines[-1])
        assert last_event["mac_address"] == mac
        assert last_event["ssid"] == ssid
        assert last_event["latitude"] == lat
        assert last_event["longitude"] == lon
        assert last_event["signal_dbm"] == signal_dbm

    # Cleanup
    os.remove(log_file)
