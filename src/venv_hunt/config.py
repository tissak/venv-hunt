# src/venv_hunt/config.py

import toml
from pathlib import Path
from typing import List, Dict, Any

CONFIG_FILE = Path.home() / ".config" / "venv-hunt" / "config.toml"

def load_config() -> Dict[str, Any]:
    """Loads the configuration from the TOML file."""
    if not CONFIG_FILE.exists():
        return {"scan_paths": []}
    
    try:
        with open(CONFIG_FILE, "r") as f:
            return toml.load(f)
    except toml.TomlDecodeError:
        # Handle corrupted config file
        return {"scan_paths": []}

def get_scan_paths() -> List[Path]:
    """Gets the list of paths to scan from the config."""
    config = load_config()
    paths_str = config.get("scan_paths", [])
    return [Path(p).expanduser() for p in paths_str]
