import pytest
import subprocess
import signal
from unittest.mock import patch, MagicMock
from aegis_dualis.core.validator import SignalValidator

@patch("aegis_dualis.core.validator.subprocess.Popen")
def test_start_audit_beacon_success(mock_popen):
    mock_process = MagicMock()
    mock_process.poll.return_value = None # Running
    mock_process.pid = 1234
    mock_popen.return_value = mock_process

    validator = SignalValidator()
    validator.start_audit_beacon("wlan0mon", "Test_SSID")

    mock_popen.assert_called_once()
    args, kwargs = mock_popen.call_args
    assert args[0] == ["airbase-ng", "-e", "Test_SSID", "-c", "6", "wlan0mon"]
    assert validator._process == mock_process

@patch("aegis_dualis.core.validator.subprocess.Popen")
def test_start_audit_beacon_already_running(mock_popen):
    mock_process = MagicMock()
    mock_process.poll.return_value = None # Running

    validator = SignalValidator()
    validator._process = mock_process

    validator.start_audit_beacon("wlan0mon", "Test_SSID")

    # Popen should not be called again
    mock_popen.assert_not_called()

@patch("aegis_dualis.core.validator.subprocess.Popen")
def test_start_audit_beacon_not_found(mock_popen, caplog):
    mock_popen.side_effect = FileNotFoundError()

    validator = SignalValidator()
    validator.start_audit_beacon("wlan0mon", "Test_SSID")

    assert "airbase-ng not found" in caplog.text

def test_stop_audit_not_running():
    validator = SignalValidator()
    validator.stop_audit()
    assert validator._process is None

@patch("aegis_dualis.core.validator.subprocess.Popen")
def test_stop_audit_success(mock_popen):
    mock_process = MagicMock()
    mock_process.poll.return_value = None # Running

    validator = SignalValidator()
    validator._process = mock_process

    validator.stop_audit()

    mock_process.send_signal.assert_called_once_with(signal.SIGTERM)
    mock_process.wait.assert_called_once_with(timeout=5.0)
    assert validator._process is None

@patch("aegis_dualis.core.validator.subprocess.Popen")
def test_stop_audit_timeout_kill(mock_popen, caplog):
    mock_process = MagicMock()
    mock_process.poll.return_value = None # Running
    mock_process.wait.side_effect = [subprocess.TimeoutExpired(cmd="airbase-ng", timeout=5.0), None]

    validator = SignalValidator()
    validator._process = mock_process

    validator.stop_audit()

    mock_process.send_signal.assert_called_once_with(signal.SIGTERM)
    mock_process.kill.assert_called_once()
    assert mock_process.wait.call_count == 2
    assert "Forcing termination..." in caplog.text
    assert validator._process is None
