import pytest
from unittest.mock import patch, MagicMock
import json
import tempfile
from pathlib import Path
from aegis_dualis.gui.map_view import GeoDashboard
import customtkinter as ctk

# We can bypass the CTkFrame initialization issues entirely by testing
# the logic of refresh_markers directly rather than instantiating the GUI
# which fails in headless CI without an X server or complex mocking.

@patch("aegis_dualis.gui.map_view.tkintermapview.TkinterMapView")
@patch("aegis_dualis.gui.map_view.DATA_DIR")
def test_refresh_markers_logic(mock_data_dir, MockMapView):
    # Setup mock data directory
    with tempfile.TemporaryDirectory() as tmpdirname:
        temp_dir = Path(tmpdirname)
        mock_data_dir.exists.return_value = True
        mock_data_dir.glob.return_value = temp_dir.glob("*.jsonl")

        # Create a mock jsonl file
        log_file = temp_dir / "diagnostic_2026-04-26.jsonl"
        with open(log_file, "w", encoding="utf-8") as f:
            f.write(json.dumps({
                "mac_address": "00:25:96:ab:cd:ef",
                "ssid": "TestNode",
                "latitude": 40.7128,
                "longitude": -74.0060,
                "signal_dbm": -55
            }) + "\n")

            f.write(json.dumps({
                "mac_address": "B8:27:EB:11:22:33",
                "ssid": "Flock_Net",
                "latitude": 34.0522,
                "longitude": -118.2437,
                "signal_dbm": -40
            }) + "\n")

        # Create a dummy class to hold the method and mock widget
        class DummyDashboard:
            def __init__(self):
                self.map_widget = MockMapView()
                self._markers = []

            # Attach the actual method logic
            refresh_markers = GeoDashboard.refresh_markers

        dashboard = DummyDashboard()

        # Execute the method
        dashboard.refresh_markers()

        # Verify map operations
        dashboard.map_widget.delete_all_marker.assert_called_once()

        # Should have plotted two markers
        assert dashboard.map_widget.set_marker.call_count == 2

        # Check the last plotted coordinate
        # Map should be centered on the last plotted point (LA coordinates)
        dashboard.map_widget.set_position.assert_called_with(34.0522, -118.2437)
