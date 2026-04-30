import json
import logging
from pathlib import Path
import customtkinter as ctk
import tkintermapview
from aegis_dualis.config import DATA_DIR

class GeoDashboard(ctk.CTkFrame):
    """
    A GeoDashboard built with customtkinter and tkintermapview.
    Displays parsed diagnostic structural data from the local JSONL logs.
    """

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header Frame
        self.header_frame = ctk.CTkFrame(self, corner_radius=0)
        self.header_frame.grid(row=0, column=0, sticky="ew")

        self.title_label = ctk.CTkLabel(
            self.header_frame,
            text="Aegis-Dualis Geo-Diagnostic Dashboard",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.title_label.pack(side="left", padx=20, pady=10)

        self.refresh_button = ctk.CTkButton(
            self.header_frame,
            text="Refresh Markers",
            command=self.refresh_markers
        )
        self.refresh_button.pack(side="right", padx=20, pady=10)

        # Map Widget
        self.map_widget = tkintermapview.TkinterMapView(self, corner_radius=0)
        self.map_widget.grid(row=1, column=0, sticky="nsew")

        # Initialize default view (e.g., somewhere central or user's locale, arbitrary default for now)
        self.map_widget.set_position(37.7749, -122.4194)  # San Francisco, CA default
        self.map_widget.set_zoom(10)

        # Track markers to avoid duplicates if required (not strictly requested but good practice)
        self._markers = []

    def refresh_markers(self):
        """
        Parses all JSONL log files in the DATA_DIR and plots the structural
        diagnostic data onto the map.
        """
        logging.info("Refreshing markers from local log files...")

        # Clear existing markers
        self.map_widget.delete_all_marker()
        self._markers.clear()

        if not DATA_DIR.exists():
            logging.warning(f"Data directory {DATA_DIR} does not exist yet.")
            return

        valid_points_found = 0

        # Parse all diagnostic JSONL files
        for log_file in DATA_DIR.glob("diagnostic_*.jsonl"):
            with open(log_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        event = json.loads(line)
                        lat = event.get("latitude")
                        lon = event.get("longitude")
                        mac = event.get("mac_address", "Unknown")
                        ssid = event.get("ssid", "Hidden")
                        dbm = event.get("signal_dbm", 0)

                        # Only plot if we have valid coordinates.
                        # In auditor.py we set them to 0.0 by default,
                        # so let's plot even 0.0 for completeness as requested.
                        if lat is not None and lon is not None:
                            text = f"MAC: {mac}\nSSID: {ssid}\nSignal: {dbm}dBm"
                            marker = self.map_widget.set_marker(
                                lat, lon, text=text
                            )
                            self._markers.append(marker)
                            valid_points_found += 1

                            # If we plotted at least one, center the map on the last one
                            self.map_widget.set_position(lat, lon)
                    except json.JSONDecodeError:
                        logging.warning(f"Failed to parse line in {log_file}")
                        continue

        logging.info(f"Plotted {valid_points_found} markers.")
