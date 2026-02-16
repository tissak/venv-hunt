# tests/conftest.py

import pytest
from pathlib import Path


@pytest.fixture
def venv_dir(tmp_path: Path) -> Path:
    """Creates a temporary directory with a valid .venv folder containing pyvenv.cfg."""
    venv = tmp_path / ".venv"
    venv.mkdir()
    (venv / "pyvenv.cfg").write_text("home = /usr/bin\nversion = 3.11.0\n")
    (venv / "lib").mkdir()
    (venv / "bin").mkdir()
    (venv / "lib" / "python3.11").mkdir()
    (venv / "lib" / "python3.11" / "site-packages").mkdir()
    (venv / "lib" / "python3.11" / "site-packages" / "test.txt").write_text("test content")
    return tmp_path


@pytest.fixture
def venv_with_metadata(tmp_path: Path) -> Path:
    """Creates a venv with sample version metadata in pyvenv.cfg."""
    venv = tmp_path / ".venv"
    venv.mkdir()
    (venv / "pyvenv.cfg").write_text(
        "home = /usr/local/bin\n"
        "version = 3.12.1\n"
        "version_info = 3.12.1.final.0\n"
        "include-system-site-packages = false\n"
        "prompt = test-env\n"
    )
    (venv / "lib").mkdir()
    return tmp_path


@pytest.fixture
def venv_with_version_info(tmp_path: Path) -> Path:
    """Creates a venv with version_info field (fallback) in pyvenv.cfg."""
    venv = tmp_path / ".venv"
    venv.mkdir()
    (venv / "pyvenv.cfg").write_text(
        "home = /usr/local/bin\n"
        "version_info = 3.10.5.final.0\n"
    )
    return tmp_path


@pytest.fixture
def venv_without_pyvenv_cfg(tmp_path: Path) -> Path:
    """Creates a directory named venv but without pyvenv.cfg (should be skipped)."""
    venv = tmp_path / "venv"
    venv.mkdir()
    (venv / "lib").mkdir()
    return tmp_path


@pytest.fixture
def venv_in_hidden_dir(tmp_path: Path) -> Path:
    """Creates a venv inside a hidden directory (should be skipped)."""
    hidden = tmp_path / ".hidden_project"
    hidden.mkdir()
    venv = hidden / ".venv"
    venv.mkdir()
    (venv / "pyvenv.cfg").write_text("home = /usr/bin\nversion = 3.11.0\n")
    return tmp_path


@pytest.fixture
def venv_with_symlinks(tmp_path: Path) -> Path:
    """Creates a venv with symlinks for folder size testing."""
    venv = tmp_path / ".venv"
    venv.mkdir()
    (venv / "pyvenv.cfg").write_text("home = /usr/bin\nversion = 3.11.0\n")
    (venv / "lib").mkdir()
    
    # Create a real file
    real_file = venv / "lib" / "real.txt"
    real_file.write_text("real content here")
    
    # Create a symlink (should be ignored in size calculation)
    symlink_path = venv / "lib" / "link.txt"
    symlink_path.symlink_to(real_file)
    
    return tmp_path


@pytest.fixture
def multiple_venvs(tmp_path: Path) -> Path:
    """Creates multiple venvs in different subdirectories."""
    # First venv
    project1 = tmp_path / "project1"
    project1.mkdir()
    venv1 = project1 / ".venv"
    venv1.mkdir()
    (venv1 / "pyvenv.cfg").write_text("version = 3.11.0\n")
    (venv1 / "lib").mkdir()
    (venv1 / "lib" / "big.txt").write_text("x" * 10000)
    
    # Second venv
    project2 = tmp_path / "project2"
    project2.mkdir()
    venv2 = project2 / "venv"
    venv2.mkdir()
    (venv2 / "pyvenv.cfg").write_text("version = 3.10.0\n")
    (venv2 / "lib").mkdir()
    (venv2 / "lib" / "small.txt").write_text("x" * 100)
    
    return tmp_path


@pytest.fixture
def empty_venv(tmp_path: Path) -> Path:
    """Creates an empty venv (no files besides pyvenv.cfg)."""
    venv = tmp_path / ".venv"
    venv.mkdir()
    (venv / "pyvenv.cfg").write_text("version = 3.11.0\n")
    return tmp_path


@pytest.fixture
def corrupted_pyvenv_cfg(tmp_path: Path) -> Path:
    """Creates a venv with corrupted pyvenv.cfg."""
    venv = tmp_path / ".venv"
    venv.mkdir()
    (venv / "pyvenv.cfg").write_text("this is not valid key=value content\n")
    return tmp_path
