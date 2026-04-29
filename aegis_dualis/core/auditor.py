import logging
import threading
from scapy.all import sniff, Dot11, Dot11Beacon, Dot11ProbeReq, Dot11Elt, RadioTap
from aegis_dualis.config import Config
from aegis_dualis.utils.logger import log_diagnostic_event

class TransparencyAuditor:
    """
    Passive diagnostic module for structural transparency.
    Monitors 802.11 management frames (Beacons and Probes) and matches
    intercepted metadata against known configuration signatures.
    """

    def __init__(self, interface: str, config: Config):
        self.interface = interface
        self.config = config
        self._stop_event = threading.Event()
        self._thread = None

        # Process prefixes to lowercase for case-insensitive matching
        self.target_prefixes = [prefix.lower() for prefix in self.config.target_oui_prefixes]
        self.target_ssids = set(self.config.audit_ssids)

    def start(self):
        """Starts the passive sniffing in a background daemon thread."""
        if self._thread and self._thread.is_alive():
            logging.warning("TransparencyAuditor is already running.")
            return

        self._stop_event.clear()
        self._thread = threading.Thread(target=self._sniff_loop, daemon=True)
        self._thread.start()
        logging.info(f"Started transparency auditor on interface {self.interface}")

    def stop(self):
        """Stops the sniffing daemon."""
        if self._thread and self._thread.is_alive():
            self._stop_event.set()
            self._thread.join(timeout=2.0)
            logging.info("Transparency auditor stopped.")

    def _sniff_loop(self):
        """Main loop for scapy sniffing."""
        # Using stop_filter to cleanly exit the sniff function
        try:
            sniff(
                iface=self.interface,
                prn=self._process_packet,
                stop_filter=lambda p: self._stop_event.is_set(),
                store=0
            )
        except Exception as e:
            logging.error(f"Error during sniffing on {self.interface}: {e}")

    def _process_packet(self, pkt):
        """Callback to process intercepted 802.11 management frames."""
        # Check if it has a 802.11 layer
        if not pkt.haslayer(Dot11):
            return

        # We are interested in Beacons (type 0, subtype 8) and Probe Requests (type 0, subtype 4)
        if pkt.type != 0 or pkt.subtype not in (4, 8):
            return

        mac_address = pkt.addr2
        if not mac_address:
            return

        mac_address_lower = mac_address.lower()
        ssid = None

        # Extract SSID from Dot11Elt
        if pkt.haslayer(Dot11Elt):
            try:
                # Type 0 is SSID
                if pkt[Dot11Elt].ID == 0:
                    ssid = pkt[Dot11Elt].info.decode('utf-8', errors='ignore')
            except Exception:
                pass

        # Extract signal strength from RadioTap if available
        signal_dbm = 0
        if pkt.haslayer(RadioTap):
            try:
                # The 'dbm_antsignal' is typically present in parsed RadioTap fields
                # Note: Scapy's RadioTap parsing sometimes puts this in different fields depending on the driver
                if hasattr(pkt[RadioTap], 'dbm_antsignal'):
                    signal_dbm = pkt[RadioTap].dbm_antsignal
                else:
                     # Fallback to checking the explicitly parsed present fields if needed,
                     # but often Scapy adds 'dBm_AntSignal'
                     pass
            except Exception:
                pass

        self._evaluate_match(mac_address_lower, ssid, signal_dbm)

    def _evaluate_match(self, mac: str, ssid: str, signal_dbm: int):
        """Evaluates extracted metadata against config and logs if matched."""
        matched = False

        # Check OUI prefix match
        # Extract the first 3 octets (e.g., '00:11:22:33:44:55' -> '00:11:22')
        prefix = mac[:8]
        if prefix in self.target_prefixes:
            matched = True

        # Check SSID match
        if not matched and ssid and ssid in self.target_ssids:
            matched = True

        if matched:
            # Assuming lat/lon would be provided by an external GPS daemon in a full implementation.
            # We set them to 0.0 for now, as fetching real coordinates typically requires gpsd integration.
            current_lat = 0.0
            current_lon = 0.0

            # The actual SSID might be None or empty string in some probe requests
            display_ssid = ssid if ssid else "<Hidden/None>"

            log_diagnostic_event(
                mac=mac,
                ssid=display_ssid,
                lat=current_lat,
                lon=current_lon,
                signal_dbm=signal_dbm
            )
            logging.debug(f"Signature Match Detected: MAC={mac}, SSID={display_ssid}")
