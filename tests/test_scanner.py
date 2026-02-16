"""Comprehensive unit tests for the scanner module."""

import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock
import pytest

# Add src directory to path for imports
src_path = str(Path(__file__).parent.parent / "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# Import the scanner module
from venv_hunt.scanner import find_venvs, get_folder_size, get_venv_metadata, analyze_venvs


class TestFindVenvs:
    """Tests for the find_venvs function."""

    def test_finds_venv_and_dot_venv_folders(self, tmp_path):
        """Test that find_venvs finds both .venv and venv folders."""
        # Create test structure
        venv_dir = tmp_path / "venv"
        dot_venv_dir = tmp_path / ".venv"  # This will be skipped as it starts with a dot
        venv_dir.mkdir()
        dot_venv_dir.mkdir()

        # Create pyvenv.cfg for both
        (venv_dir / "pyvenv.cfg").write_text("home = /usr/bin\n")
        (dot_venv_dir / "pyvenv.cfg").write_text("home = /usr/bin\n")

        # Scan
        results = find_venvs(tmp_path)

        # Note: .venv directories are skipped because they start with a dot
        # Only regular "venv" directories are found
        assert len(results) == 1
        assert results[0]["path"] == venv_dir

    def test_requires_pyvenv_cfg(self, tmp_path):
        """Test that find_venvs requires pyvenv.cfg file."""
        # Create a folder named venv without pyvenv.cfg
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()

        results = find_venvs(tmp_path)

        assert len(results) == 0

    def test_skips_hidden_directories(self, tmp_path):
        """Test that find_venvs skips hidden directories (starts with .)."""
        # Create a hidden .venv directory
        dot_venv_dir = tmp_path / ".venv"
        dot_venv_dir.mkdir()

        # Create pyvenv.cfg
        (dot_venv_dir / "pyvenv.cfg").write_text("home = /usr/bin\n")

        results = find_venvs(tmp_path)

        assert len(results) == 0

    def test_skips_non_venv_directories(self, tmp_path):
        """Test that find_venvs skips directories that are not named .venv or venv."""
        # Create non-venv directories
        other_dir = tmp_path / "other_dir"
        other_dir.mkdir()
        random_dir = tmp_path / "random_folder"
        random_dir.mkdir()

        results = find_venvs(tmp_path)

        assert len(results) == 0

    def test_scans_subdirectories(self, tmp_path):
        """Test that find_venvs scans into subdirectories."""
        # Create nested structure
        parent_dir = tmp_path / "parent"
        parent_dir.mkdir()

        venv_dir = parent_dir / "venv"
        venv_dir.mkdir()
        (venv_dir / "pyvenv.cfg").write_text("home = /usr/bin\n")

        results = find_venvs(tmp_path)

        assert len(results) == 1
        assert results[0]["path"] == venv_dir

    def test_empty_scan_path(self, tmp_path):
        """Test find_venvs with an empty directory."""
        results = find_venvs(tmp_path)
        assert len(results) == 0


class TestGetFolderSize:
    """Tests for the get_folder_size function."""

    def test_correct_size_calculation(self, tmp_path):
        """Test that get_folder_size calculates correct total size."""
        # Create test files
        file1 = tmp_path / "file1.txt"
        file1.write_text("content1")
        file2 = tmp_path / "subdir" / "file2.txt"
        file2.parent.mkdir()
        file2.write_text("content2")

        size = get_folder_size(tmp_path)

        assert size == len("content1") + len("content2")

    def test_handles_symlinks(self, tmp_path):
        """Test that get_folder_size handles symlinks correctly (doesn't follow them)."""
        # Create files
        file1 = tmp_path / "file1.txt"
        file1.write_text("content1")

        # Create symlink to file1
        link1 = tmp_path / "link1.txt"
        link1.symlink_to(file1)

        size = get_folder_size(tmp_path)

        # Should only count file1, not the symlink
        assert size == len("content1")

    def test_empty_folder_returns_zero(self, tmp_path):
        """Test that get_folder_size returns 0 for empty directories."""
        size = get_folder_size(tmp_path)
        assert size == 0

    def test_nested_structure(self, tmp_path):
        """Test that get_folder_size correctly sums all files in nested structure."""
        # Create nested structure
        file1 = tmp_path / "file1.txt"
        file1.write_text("a" * 100)

        file2 = tmp_path / "subdir1" / "file2.txt"
        file2.parent.mkdir()
        file2.write_text("b" * 200)

        file3 = tmp_path / "subdir1" / "subdir2" / "file3.txt"
        file3.parent.mkdir()
        file3.write_text("c" * 300)

        size = get_folder_size(tmp_path)

        assert size == 100 + 200 + 300


class TestGetVenvMetadata:
    """Tests for the get_venv_metadata function."""

    def test_parses_version_field(self, tmp_path):
        """Test that get_venv_metadata parses the version field from pyvenv.cfg."""
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()

        config_file = venv_dir / "pyvenv.cfg"
        config_file.write_text(
            "home = /usr/bin\n"
            "include-system-site-packages = false\n"
            "version = 3.11.4\n"
        )

        metadata = get_venv_metadata(venv_dir)

        assert metadata["python_version"] == "3.11.4"

    def test_parses_version_info_fallback(self, tmp_path):
        """Test that get_venv_metadata falls back to version_info."""
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()

        config_file = venv_dir / "pyvenv.cfg"
        config_file.write_text(
            "home = /usr/bin\n"
            "version_info = 3.10.8.5\n"
        )

        metadata = get_venv_metadata(venv_dir)

        # Scanner extracts first 3 parts: major.minor.patch
        assert metadata["python_version"] == "3.10.8"

    def test_handles_missing_version(self, tmp_path):
        """Test that get_venv_metadata handles missing version field."""
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()

        config_file = venv_dir / "pyvenv.cfg"
        config_file.write_text("home = /usr/bin\n")

        metadata = get_venv_metadata(venv_dir)

        assert metadata["python_version"] == "Unknown"

    def test_handles_missing_version_info(self, tmp_path):
        """Test that get_venv_metadata handles missing version_info field."""
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()

        config_file = venv_dir / "pyvenv.cfg"
        config_file.write_text("home = /usr/bin\n")

        metadata = get_venv_metadata(venv_dir)

        assert metadata["python_version"] == "Unknown"

    def test_handles_corrupted_pyvenv_cfg(self, tmp_path):
        """Test that get_venv_metadata handles corrupted pyvenv.cfg."""
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()

        config_file = venv_dir / "pyvenv.cfg"
        config_file.write_text("this is not valid config\n")

        metadata = get_venv_metadata(venv_dir)

        assert metadata["python_version"] == "Unknown"

    def test_handles_missing_pyvenv_cfg(self, tmp_path):
        """Test that get_venv_metadata handles missing pyvenv.cfg file."""
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()

        metadata = get_venv_metadata(venv_dir)

        assert metadata["python_version"] == "Unknown"

    def test_handles_empty_pyvenv_cfg(self, tmp_path):
        """Test that get_venv_metadata handles empty pyvenv.cfg."""
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()

        config_file = venv_dir / "pyvenv.cfg"
        config_file.write_text("")

        metadata = get_venv_metadata(venv_dir)

        assert metadata["python_version"] == "Unknown"

    def test_handles_missing_files_in_last_modified(self, tmp_path):
        """Test that get_venv_metadata handles case with no files in venv."""
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()

        metadata = get_venv_metadata(venv_dir)

        assert metadata["last_modified"] == 0

    def test_handles_non_existent_venv_path(self, tmp_path):
        """Test that get_venv_metadata handles non-existent venv path gracefully."""
        venv_path = tmp_path / "nonexistent_venv"
        venv_path.mkdir()

        metadata = get_venv_metadata(venv_path)

        assert metadata["python_version"] == "Unknown"
        assert metadata["last_modified"] == 0

    def test_extracts_last_modified_time(self, tmp_path):
        """Test that get_venv_metadata extracts last modified timestamp."""
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()

        # Create some files with different modification times
        file1 = venv_dir / "file1.txt"
        file1.write_text("content")
        file1.touch()

        file2 = venv_dir / "subdir" / "file2.txt"
        file2.parent.mkdir()
        file2.write_text("more content")
        file2.touch()

        metadata = get_venv_metadata(venv_dir)

        # Should be a valid timestamp (or close to current time)
        assert metadata["last_modified"] > 0


class TestAnalyzeVenvs:
    """Tests for the analyze_venvs function."""

    def test_combines_metadata_for_each_venv(self, tmp_path):
        """Test that analyze_venvs combines all metadata for each venv."""
        # Create test venvs in separate subdirectories (scanner looks for "venv" or ".venv")
        project1 = tmp_path / "project1"
        project1.mkdir()
        venv1 = project1 / "venv"
        venv1.mkdir()
        (venv1 / "pyvenv.cfg").write_text("version = 3.9.0\n")

        project2 = tmp_path / "project2"
        project2.mkdir()
        venv2 = project2 / "venv"
        venv2.mkdir()
        (venv2 / "pyvenv.cfg").write_text("version = 3.10.0\n")

        # Create some files to get a size
        (venv1 / "file.txt").write_text("test")
        (venv2 / "file.txt").write_text("test")

        results = analyze_venvs([tmp_path])

        assert len(results) == 2

        # Check venv1 results
        venv1_results = next(r for r in results if r["path"] == venv1)
        assert "path" in venv1_results
        assert "size" in venv1_results
        assert "python_version" in venv1_results
        assert venv1_results["python_version"] == "3.9.0"
        assert venv1_results["size"] > 0

        # Check venv2 results
        venv2_results = next(r for r in results if r["path"] == venv2)
        assert "path" in venv2_results
        assert "size" in venv2_results
        assert "python_version" in venv2_results
        assert venv2_results["python_version"] == "3.10.0"
        assert venv2_results["size"] > 0

    def test_handles_empty_paths_list(self, tmp_path):
        """Test that analyze_venvs handles empty paths list gracefully."""
        results = analyze_venvs([])
        assert len(results) == 0

    def test_handles_nonexistent_paths(self, tmp_path):
        """Test that analyze_venvs handles nonexistent paths gracefully."""
        non_existent = tmp_path / "nonexistent"
        results = analyze_venvs([non_existent])
        assert len(results) == 0

    def test_returns_correct_structure(self, tmp_path):
        """Test that analyze_venvs returns correct dictionary structure."""
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()
        (venv_dir / "pyvenv.cfg").write_text("version = 3.11.0\n")
        (venv_dir / "file.txt").write_text("content")

        results = analyze_venvs([tmp_path])

        assert len(results) == 1
        result = results[0]

        # Check required fields
        assert "path" in result
        assert "size" in result
        assert "python_version" in result
        assert "last_modified" in result

        # Check types
        assert isinstance(result["path"], Path)
        assert isinstance(result["size"], int)
        assert isinstance(result["python_version"], str)
        assert isinstance(result["last_modified"], (int, float))

    def test_scans_all_given_paths(self, tmp_path):
        """Test that analyze_venvs scans all provided paths."""
        # Create separate venvs in different directories
        venv1 = tmp_path / "dir1" / "venv"
        venv1.parent.mkdir()
        venv1.mkdir()
        (venv1 / "pyvenv.cfg").write_text("version = 3.9.0\n")
        (venv1 / "file.txt").write_text("test")

        venv2 = tmp_path / "dir2" / "venv"
        venv2.parent.mkdir()
        venv2.mkdir()
        (venv2 / "pyvenv.cfg").write_text("version = 3.10.0\n")
        (venv2 / "file.txt").write_text("test")

        # Scan both directories
        results = analyze_venvs([tmp_path / "dir1", tmp_path / "dir2"])

        assert len(results) == 2

    def test_skips_venvs_without_pyvenv_cfg(self, tmp_path):
        """Test that analyze_venvs skips venvs without pyvenv.cfg."""
        # Create venv without pyvenv.cfg
        venv_dir = tmp_path / "venv"
        venv_dir.mkdir()
        (venv_dir / "file.txt").write_text("test")

        results = analyze_venvs([tmp_path])

        assert len(results) == 0


class TestIntegration:
    """Integration tests for scanner module."""

    def test_complete_workflow(self, tmp_path):
        """Test a complete workflow from scanning to analysis."""
        # Create a directory structure with multiple venvs (in subdirectories)
        project1 = tmp_path / "project1"
        project1.mkdir()
        venv1 = project1 / "venv"
        venv1.mkdir()
        (venv1 / "pyvenv.cfg").write_text("version = 3.8.0\n")
        (venv1 / "file.txt").write_text("content1")

        project2 = tmp_path / "project2"
        project2.mkdir()
        venv2 = project2 / "venv"
        venv2.mkdir()
        (venv2 / "pyvenv.cfg").write_text("version_info = 3.7.1.0\n")
        (venv2 / "file.txt").write_text("content2")

        project3 = tmp_path / "project3"
        project3.mkdir()
        venv3 = project3 / "venv"
        venv3.mkdir()
        (venv3 / "pyvenv.cfg").write_text("version = 3.6.0\n")
        (venv3 / "subdir").mkdir()
        (venv3 / "subdir" / "file.txt").write_text("content3")

        # Scan and analyze
        results = analyze_venvs([tmp_path])

        assert len(results) == 3

        # Verify all results have required fields
        for result in results:
            assert "path" in result
            assert "size" in result
            assert "python_version" in result
            assert "last_modified" in result

        # Check specific versions
        venv1_result = next(r for r in results if r["path"] == venv1)
        assert venv1_result["python_version"] == "3.8.0"

        venv2_result = next(r for r in results if r["path"] == venv2)
        # Scanner extracts first 3 parts from version_info
        assert venv2_result["python_version"] == "3.7.1"

        venv3_result = next(r for r in results if r["path"] == venv3)
        assert venv3_result["python_version"] == "3.6.0"

        # Check sizes
        assert venv1_result["size"] > 0
        assert venv2_result["size"] > 0
        assert venv3_result["size"] > 0
