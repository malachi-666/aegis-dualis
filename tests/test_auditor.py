import pytest
import time
from unittest.mock import patch, MagicMock
from scapy.all import Dot11, Dot11Elt, RadioTap, Dot11Beacon
from aegis_dualis.config import Config
from aegis_dualis.core.auditor import TransparencyAuditor

@pytest.fixture
def test_config():
    return Config(
        target_oui_prefixes=["00:25:96"],
        audit_ssids=["Flock_Maintenance_Network"]
    )

def test_auditor_start_stop(test_config):
    auditor = TransparencyAuditor(interface="wlan0", config=test_config)

    # We shouldn't patch sniff here if we just want to test thread state,
    # because if sniff returns immediately, the thread dies instantly.
    # Instead, we mock the _sniff_loop directly to keep the thread alive.
    with patch.object(auditor, '_sniff_loop', wraps=lambda: time.sleep(1)):
        auditor.start()
        assert auditor._thread is not None
        assert auditor._thread.is_alive()

        auditor.stop()
        assert auditor._stop_event.is_set()

@patch("aegis_dualis.core.auditor.log_diagnostic_event")
def test_auditor_evaluate_match_oui(mock_log, test_config):
    auditor = TransparencyAuditor(interface="wlan0", config=test_config)
    auditor._evaluate_match("00:25:96:ab:cd:ef", "SomeOtherSSID", -45)
    mock_log.assert_called_once_with(mac="00:25:96:ab:cd:ef", ssid="SomeOtherSSID", lat=0.0, lon=0.0, signal_dbm=-45)

@patch("aegis_dualis.core.auditor.log_diagnostic_event")
def test_auditor_evaluate_match_ssid(mock_log, test_config):
    auditor = TransparencyAuditor(interface="wlan0", config=test_config)
    auditor._evaluate_match("11:22:33:ab:cd:ef", "Flock_Maintenance_Network", -60)
    mock_log.assert_called_once_with(mac="11:22:33:ab:cd:ef", ssid="Flock_Maintenance_Network", lat=0.0, lon=0.0, signal_dbm=-60)

@patch("aegis_dualis.core.auditor.log_diagnostic_event")
def test_auditor_evaluate_no_match(mock_log, test_config):
    auditor = TransparencyAuditor(interface="wlan0", config=test_config)
    auditor._evaluate_match("aa:bb:cc:dd:ee:ff", "NormalNetwork", -70)
    mock_log.assert_not_called()

@patch("aegis_dualis.core.auditor.log_diagnostic_event")
def test_auditor_process_packet(mock_log, test_config):
    auditor = TransparencyAuditor(interface="wlan0", config=test_config)

    # Create a mock scapy Beacon packet
    # RadioTap parsing in scapy doesn't allow passing dbm_antsignal in init easily, so we just set it directly on the object later or mock it.
    pkt = RadioTap()/Dot11(type=0, subtype=8, addr2="00:25:96:aa:bb:cc")/Dot11Beacon()/Dot11Elt(ID=0, info=b"TargetNet")

    # Manually attach dbm_antsignal since it's dynamic during real parsing
    pkt[RadioTap].dbm_antsignal = -50

    auditor._process_packet(pkt)

    # Should be logged due to OUI match
    mock_log.assert_called_once_with(mac="00:25:96:aa:bb:cc", ssid="TargetNet", lat=0.0, lon=0.0, signal_dbm=-50)
