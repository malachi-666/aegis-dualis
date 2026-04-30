import logging
import subprocess
import signal
from typing import Optional

class SignalValidator:
    """
    Module to verify IoT failover resilience.
    Uses airbase-ng to broadcast test SSIDs and observe device reconnection logic.
    """

    def __init__(self):
        self._process: Optional[subprocess.Popen] = None
        self.interface: Optional[str] = None
        self.target_ssid: Optional[str] = None

    def start_audit_beacon(self, interface: str, target_ssid: str) -> None:
        """
        Starts broadcasting a test SSID using airbase-ng.

        Args:
            interface (str): The wireless interface in monitor mode (e.g., 'wlan0mon').
            target_ssid (str): The SSID to broadcast.
        """
        if self._process is not None and self._process.poll() is None:
            logging.warning("An audit beacon is already running. Stop it first.")
            return

        self.interface = interface
        self.target_ssid = target_ssid

        # Launch airbase-ng
        # -e: SSID
        # -c: channel (defaulting to 6 for standard testing, though typically configurable)
        command = ["airbase-ng", "-e", self.target_ssid, "-c", "6", self.interface]

        try:
            logging.info(f"Starting audit beacon on {self.interface} for SSID '{self.target_ssid}'...")
            self._process = subprocess.Popen(
                command,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_IGN) # Ignore SIGINT in child
            )
            logging.info(f"Audit beacon started with PID {self._process.pid}.")
        except FileNotFoundError:
            logging.error("airbase-ng not found. Please ensure aircrack-ng suite is installed.")
        except Exception as e:
            logging.error(f"Failed to start audit beacon: {e}")

    def stop_audit(self) -> None:
        """
        Stops the currently running audit beacon cleanly.
        """
        if self._process is None or self._process.poll() is not None:
            logging.info("No active audit beacon to stop.")
            self._process = None
            return

        try:
            logging.info(f"Stopping audit beacon (PID {self._process.pid})...")
            # We explicitly ignored SIGINT in the child, so we use SIGTERM for graceful shutdown
            self._process.send_signal(signal.SIGTERM)

            # Wait for clean termination
            try:
                self._process.wait(timeout=5.0)
            except subprocess.TimeoutExpired:
                logging.warning("Audit beacon did not terminate cleanly. Forcing termination...")
                self._process.kill()
                self._process.wait()

            logging.info("Audit beacon stopped successfully.")
        except Exception as e:
            logging.error(f"Error while stopping audit beacon: {e}")
        finally:
            self._process = None
