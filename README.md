# Aegis-Dualis

Aegis-Dualis is a Systemic RF Diagnostic and Infrastructure Mapping Suite designed for Kali Linux.
It functions as a counter-surveillance and GEOINT mapping tool, capable of identifying and tracking
privatized ALPR systems like Flock.

## Features

- RF Signature Scanning: Detect known RF signatures associated with tracking infrastructure.
- GEOINT Mapping: Generate maps visualizing the locations of detected systems.

## Installation

You can install this tool in a virtual environment using `pip`:

```bash
python3 -m venv venv
source venv/bin/activate
pip install .
```

## Usage

Run the CLI tool after installation:

```bash
# Display help
aegis --help

# Scan for RF signatures
aegis scan

# Generate a map
aegis map --output known_systems.html
```

## Requirements

- Python 3.12+
- Scapy (for packet/RF inspection, often requires root)
- Click (CLI framework)
- Folium (Mapping)
- Requests (API interactions)
- PyYAML (for reading signatures)
