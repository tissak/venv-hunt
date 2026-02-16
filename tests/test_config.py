# tests/test_config.py

import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
import toml

from venv_hunt.config import load_config, get_scan_paths, CONFIG_FILE


class TestLoadConfig:
    """Tests for load_config function."""

    def test_loads_valid_toml(self, tmp_path: Path, monkeypatch):
        """Should load and parse valid TOML config."""
        config_dir = tmp_path / ".config" / "venv-hunt"
        config_dir.mkdir(parents=True)
        config_file = config_dir / "config.toml"
        config_file.write_text('scan_paths = ["~/projects", "~/work"]\n')
        
        monkeypatch.setattr("venv_hunt.config.CONFIG_FILE", config_file)
        
        config = load_config()
        assert config == {"scan_paths": ["~/projects", "~/work"]}

    def test_handles_missing_config_file(self, tmp_path: Path, monkeypatch):
        """Should return default when config file doesn't exist."""
        nonexistent = tmp_path / "nonexistent" / "config.toml"
        monkeypatch.setattr("venv_hunt.config.CONFIG_FILE", nonexistent)
        
        config = load_config()
        assert config == {"scan_paths": []}

    def test_handles_corrupted_toml(self, tmp_path: Path, monkeypatch):
        """Should return default when config file is corrupted."""
        config_dir = tmp_path / ".config" / "venv-hunt"
        config_dir.mkdir(parents=True)
        config_file = config_dir / "config.toml"
        config_file.write_text('this is not valid toml [[[\n')
        
        monkeypatch.setattr("venv_hunt.config.CONFIG_FILE", config_file)
        
        config = load_config()
        assert config == {"scan_paths": []}

    def test_handles_empty_config(self, tmp_path: Path, monkeypatch):
        """Should handle empty config file."""
        config_dir = tmp_path / ".config" / "venv-hunt"
        config_dir.mkdir(parents=True)
        config_file = config_dir / "config.toml"
        config_file.write_text('')
        
        monkeypatch.setattr("venv_hunt.config.CONFIG_FILE", config_file)
        
        config = load_config()
        assert config == {}


class TestGetScanPaths:
    """Tests for get_scan_paths function."""

    def test_expands_home_tilde(self, tmp_path: Path, monkeypatch):
        """Should expand ~ to home directory."""
        config_dir = tmp_path / ".config" / "venv-hunt"
        config_dir.mkdir(parents=True)
        config_file = config_dir / "config.toml"
        config_file.write_text('scan_paths = ["~/projects"]\n')
        
        monkeypatch.setattr("venv_hunt.config.CONFIG_FILE", config_file)
        
        paths = get_scan_paths()
        assert len(paths) == 1
        assert "~" not in str(paths[0])
        assert "projects" in str(paths[0])

    def test_returns_empty_list_when_no_config(self, tmp_path: Path, monkeypatch):
        """Should return empty list when no config exists."""
        nonexistent = tmp_path / "nonexistent" / "config.toml"
        monkeypatch.setattr("venv_hunt.config.CONFIG_FILE", nonexistent)
        
        paths = get_scan_paths()
        assert paths == []

    def test_returns_multiple_paths(self, tmp_path: Path, monkeypatch):
        """Should return all configured paths."""
        config_dir = tmp_path / ".config" / "venv-hunt"
        config_dir.mkdir(parents=True)
        config_file = config_dir / "config.toml"
        config_file.write_text('scan_paths = ["~/projects", "~/work", "/opt/code"]\n')
        
        monkeypatch.setattr("venv_hunt.config.CONFIG_FILE", config_file)
        
        paths = get_scan_paths()
        assert len(paths) == 3

    def test_returns_path_objects(self, tmp_path: Path, monkeypatch):
        """Should return Path objects, not strings."""
        config_dir = tmp_path / ".config" / "venv-hunt"
        config_dir.mkdir(parents=True)
        config_file = config_dir / "config.toml"
        config_file.write_text('scan_paths = ["~/projects"]\n')
        
        monkeypatch.setattr("venv_hunt.config.CONFIG_FILE", config_file)
        
        paths = get_scan_paths()
        assert all(isinstance(p, Path) for p in paths)

    def test_handles_missing_scan_paths_key(self, tmp_path: Path, monkeypatch):
        """Should return empty list when scan_paths key is missing."""
        config_dir = tmp_path / ".config" / "venv-hunt"
        config_dir.mkdir(parents=True)
        config_file = config_dir / "config.toml"
        config_file.write_text('other_setting = "value"\n')
        
        monkeypatch.setattr("venv_hunt.config.CONFIG_FILE", config_file)
        
        paths = get_scan_paths()
        assert paths == []
