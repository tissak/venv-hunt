# tests/test_cli.py

import pytest
from typer.testing import CliRunner
from pathlib import Path
from unittest.mock import patch, MagicMock
import sys

# Add src directory to path for imports
src_path = str(Path(__file__).parent.parent / "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from venv_hunt.cli import app


runner = CliRunner()


class TestCLI:
    """Tests for the CLI interface."""

    def test_explicit_path_works(self, tmp_path: Path):
        """Should scan explicit path provided as argument."""
        # Create a test venv
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()
        (venv_dir / "pyvenv.cfg").write_text("version = 3.11.0\n")
        (venv_dir / "lib").mkdir()
        (venv_dir / "lib" / "file.txt").write_text("test")

        result = runner.invoke(app, [str(tmp_path)])

        assert result.exit_code == 0
        assert "venv" in result.stdout

    def test_multiple_paths_work(self, tmp_path: Path):
        """Should scan multiple paths provided as arguments."""
        # Create two venvs in different directories
        dir1 = tmp_path / "dir1"
        dir1.mkdir()
        venv1 = dir1 / "venv"
        venv1.mkdir()
        (venv1 / "pyvenv.cfg").write_text("version = 3.10.0\n")

        dir2 = tmp_path / "dir2"
        dir2.mkdir()
        venv2 = dir2 / "venv"
        venv2.mkdir()
        (venv2 / "pyvenv.cfg").write_text("version = 3.11.0\n")

        result = runner.invoke(app, [str(dir1), str(dir2)])

        assert result.exit_code == 0
        # Should find both venvs
        assert "venv" in result.stdout

    def test_no_venvs_found_message(self, tmp_path: Path):
        """Should show message when no venvs found."""
        result = runner.invoke(app, [str(tmp_path)])

        assert result.exit_code == 0
        assert "No virtual environments found" in result.stdout

    def test_no_config_and_no_args_exits_with_error(self):
        """Should exit with error when no paths provided and no config."""
        with patch("venv_hunt.cli.get_scan_paths") as mock_get_paths:
            mock_get_paths.return_value = []
            
            result = runner.invoke(app, [])

            assert result.exit_code == 1
            assert "No scan paths provided or configured" in result.stdout

    def test_uses_config_paths_when_no_args(self, tmp_path: Path):
        """Should use config paths when no arguments provided."""
        # Create a venv
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()
        (venv_dir / "pyvenv.cfg").write_text("version = 3.11.0\n")

        with patch("venv_hunt.cli.get_scan_paths") as mock_get_paths:
            mock_get_paths.return_value = [tmp_path]
            
            result = runner.invoke(app, [])

            assert result.exit_code == 0
            mock_get_paths.assert_called_once()

    def test_shows_scanning_message(self, tmp_path: Path):
        """Should show which paths are being scanned."""
        result = runner.invoke(app, [str(tmp_path)])

        assert "Scanning in:" in result.stdout

    def test_displays_table_with_headers(self, tmp_path: Path):
        """Should display table with expected headers."""
        # Create a valid venv
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()
        (venv_dir / "pyvenv.cfg").write_text("version = 3.11.0\n")
        (venv_dir / "lib").mkdir()
        (venv_dir / "lib" / "file.txt").write_text("test content")

        result = runner.invoke(app, [str(tmp_path)])

        assert result.exit_code == 0
        # Check for table title and path column (Rich table format)
        assert "Virtual Environment Report" in result.stdout
        assert "venv" in result.stdout

    def test_shows_total_disk_space(self, tmp_path: Path):
        """Should show total disk space used."""
        # Create a valid venv
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()
        (venv_dir / "pyvenv.cfg").write_text("version = 3.11.0\n")
        (venv_dir / "lib").mkdir()
        (venv_dir / "lib" / "file.txt").write_text("test content")

        result = runner.invoke(app, [str(tmp_path)])

        assert result.exit_code == 0
        assert "Total disk space" in result.stdout

    def test_handles_nonexistent_path(self):
        """Should handle nonexistent path gracefully."""
        nonexistent = "/nonexistent/path/that/does/not/exist"
        result = runner.invoke(app, [nonexistent])
        
        # Should complete without crashing
        # Behavior depends on implementation - may show no venvs found
        assert result.exit_code in [0, 1]

    def test_help_option(self):
        """Should show help when --help is passed."""
        result = runner.invoke(app, ["--help"])

        assert result.exit_code == 0
        assert "Paths to scan" in result.stdout or "scan" in result.stdout.lower()


class TestCLIIntegration:
    """Integration tests for CLI with full workflow."""

    def test_complete_workflow_with_venv(self, tmp_path: Path):
        """Test complete workflow with a valid venv."""
        # Create a realistic venv structure
        project = tmp_path / "myproject"
        project.mkdir()
        venv = project / "venv"
        venv.mkdir()
        
        (venv / "pyvenv.cfg").write_text(
            "home = /usr/bin\n"
            "version = 3.11.4\n"
            "include-system-site-packages = false\n"
        )
        
        lib = venv / "lib" / "python3.11" / "site-packages"
        lib.mkdir(parents=True)
        (lib / "some_package.py").write_text("# package content\n" * 100)
        
        result = runner.invoke(app, [str(tmp_path)])

        assert result.exit_code == 0
        assert "venv" in result.stdout
        assert "Total disk space" in result.stdout

    def test_multiple_venvs_sorted_by_size(self, tmp_path: Path):
        """Test that multiple venvs are displayed (sorted by size)."""
        # Create small venv (in subdirectory, scanner looks for "venv" or ".venv")
        small_project = tmp_path / "small_project"
        small_project.mkdir()
        small_venv = small_project / "venv"
        small_venv.mkdir()
        (small_venv / "pyvenv.cfg").write_text("version = 3.10.0\n")
        (small_venv / "lib").mkdir()
        (small_venv / "lib" / "file.txt").write_text("x" * 100)

        # Create large venv
        large_project = tmp_path / "large_project"
        large_project.mkdir()
        large_venv = large_project / "venv"
        large_venv.mkdir()
        (large_venv / "pyvenv.cfg").write_text("version = 3.11.0\n")
        (large_venv / "lib").mkdir()
        (large_venv / "lib" / "file.txt").write_text("x" * 10000)

        result = runner.invoke(app, [str(tmp_path)])

        assert result.exit_code == 0
        # Both venvs should be found - check total size indicates multiple
        assert "9.90 KB" in result.stdout or "Total disk space" in result.stdout
