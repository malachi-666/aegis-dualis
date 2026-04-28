import os
import yaml
from dataclasses import dataclass, field
from typing import List
from pathlib import Path

DATA_DIR = Path.home() / ".aegis_data"

@dataclass
class Config:
    target_oui_prefixes: List[str] = field(default_factory=list)
    audit_ssids: List[str] = field(default_factory=list)

    @classmethod
    def load(cls, config_path: str = "signatures.yaml") -> 'Config':
        """Safely load signatures.yaml from the root directory."""
        # Calculate absolute path to project root relative to this file if default
        if config_path == "signatures.yaml":
            base_dir = Path(__file__).parent.parent
            full_path = base_dir / config_path
        else:
            full_path = Path(config_path)

        try:
            with open(full_path, 'r') as f:
                data = yaml.safe_load(f) or {}
                return cls(
                    target_oui_prefixes=data.get('target_oui_prefixes', []),
                    audit_ssids=data.get('audit_ssids', [])
                )
        except Exception as e:
            print(f"Error loading config from {full_path}: {e}")
            return cls()
