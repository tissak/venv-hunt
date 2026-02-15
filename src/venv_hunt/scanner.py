# src/venv_hunt/scanner.py

import os
from pathlib import Path
from typing import List, Dict, Any

def find_venvs(scan_path: Path) -> List[Dict[str, Any]]:
    """Finds all venv folders in a given path."""
    found_venvs = []
    for root, dirs, _ in os.walk(scan_path):
        # To avoid scanning deep into non-relevant directories, we can prune the search
        dirs[:] = [d for d in dirs if not d.startswith('.')]

        for dir_name in dirs:
            if dir_name == ".venv" or dir_name == "venv":
                venv_path = Path(root) / dir_name
                # Check for pyvenv.cfg to be more certain it's a venv
                if (venv_path / "pyvenv.cfg").exists():
                    found_venvs.append({"path": venv_path})
    return found_venvs

def get_folder_size(folder_path: Path) -> int:
    """Calculates the total size of a directory."""
    total_size = 0
    for dirpath, _, filenames in os.walk(folder_path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            if not os.path.islink(fp):
                total_size += os.path.getsize(fp)
    return total_size

def get_venv_metadata(venv_path: Path) -> Dict[str, Any]:
    """Extracts metadata from a venv's pyvenv.cfg file."""
    config_file = venv_path / "pyvenv.cfg"
    metadata = {}
    try:
        with open(config_file, 'r') as f:
            for line in f:
                if "=" in line:
                    key, value = line.strip().split('=', 1)
                    metadata[key.strip()] = value.strip()
        
        # Extract Python version
        version = metadata.get("version")
        if not version:
            # Fallback for some venv configurations
            version_str = metadata.get("version_info")
            if version_str:
                parts = version_str.split('.')
                version = f"{parts[0]}.{parts[1]}.{parts[2]}" if len(parts) > 2 else "?.?.?"

        metadata['python_version'] = version or "Unknown"

    except (FileNotFoundError, IndexError):
        metadata['python_version'] = "Unknown"

    # Get last modified time
    try:
        # Get the timestamp of the most recently modified file in the venv
        latest_time = 0
        for root, _, files in os.walk(venv_path):
            for file in files:
                path = os.path.join(root, file)
                if not os.path.islink(path):
                    mod_time = os.path.getmtime(path)
                    if mod_time > latest_time:
                        latest_time = mod_time
        metadata['last_modified'] = latest_time
    except FileNotFoundError:
        metadata['last_modified'] = 0

    return metadata


def analyze_venvs(paths: List[Path]) -> List[Dict[str, Any]]:
    """Analyzes all venvs found in the given paths."""
    all_venvs = []
    for path in paths:
        venvs = find_venvs(path)
        for venv in venvs:
            venv_path = venv["path"]
            size = get_folder_size(venv_path)
            metadata = get_venv_metadata(venv_path)
            all_venvs.append({
                "path": venv_path,
                "size": size,
                **metadata
            })
    return all_venvs
