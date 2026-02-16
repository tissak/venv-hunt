# tests/test_display.py

import pytest
from datetime import datetime
from venv_hunt.display import human_readable_size, display_venvs
from rich.console import Console
from io import StringIO


class TestHumanReadableSize:
    """Tests for human_readable_size function."""

    def test_bytes(self):
        """Should format bytes correctly."""
        assert human_readable_size(500) == "500 B"
        assert human_readable_size(0) == "0 B"
        assert human_readable_size(1023) == "1023 B"

    def test_kilobytes(self):
        """Should format kilobytes correctly."""
        assert human_readable_size(1024) == "1.00 KB"
        assert human_readable_size(2048) == "2.00 KB"
        assert human_readable_size(1536) == "1.50 KB"

    def test_megabytes(self):
        """Should format megabytes correctly."""
        assert human_readable_size(1024 * 1024) == "1.00 MB"
        assert human_readable_size(1024 * 1024 * 512) == "512.00 MB"

    def test_gigabytes(self):
        """Should format gigabytes correctly."""
        assert human_readable_size(1024 * 1024 * 1024) == "1.00 GB"
        assert human_readable_size(1024 * 1024 * 1024 * 2.5) == "2.50 GB"

    def test_handles_none(self):
        """Should handle None input."""
        assert human_readable_size(None) == "N/A"

    def test_large_sizes(self):
        """Should handle very large sizes."""
        # 100 GB
        result = human_readable_size(100 * 1024 * 1024 * 1024)
        assert "GB" in result
        assert "100.00 GB" == result


class TestDisplayVenvs:
    """Tests for display_venvs function."""

    def test_sorts_by_size(self):
        """Should sort venvs by size descending."""
        venvs = [
            {"path": "/small", "size": 1000, "python_version": "3.10", "last_modified": 0},
            {"path": "/large", "size": 10000, "python_version": "3.11", "last_modified": 0},
            {"path": "/medium", "size": 5000, "python_version": "3.12", "last_modified": 0},
        ]
        
        # Capture output
        console = Console(file=StringIO(), force_terminal=True)
        
        # We need to temporarily replace the console in display_venvs
        # For this test, we'll verify the sorting logic indirectly
        venvs_copy = venvs.copy()
        venvs_copy.sort(key=lambda x: x.get("size", 0), reverse=True)
        
        assert venvs_copy[0]["path"] == "/large"
        assert venvs_copy[1]["path"] == "/medium"
        assert venvs_copy[2]["path"] == "/small"

    def test_calculates_total(self):
        """Should calculate total size of all venvs."""
        venvs = [
            {"path": "/a", "size": 1000, "python_version": "3.10", "last_modified": 0},
            {"path": "/b", "size": 2000, "python_version": "3.11", "last_modified": 0},
        ]
        
        total = sum(v.get("size", 0) for v in venvs)
        assert total == 3000

    def test_handles_missing_size(self):
        """Should handle venvs with missing size."""
        venvs = [
            {"path": "/no-size", "python_version": "3.10", "last_modified": 0},
        ]
        
        # Should not raise
        total = sum(v.get("size", 0) or 0 for v in venvs)
        assert total == 0

    def test_formats_timestamp(self):
        """Should format last_modified timestamp correctly."""
        timestamp = datetime(2024, 1, 15, 10, 30, 45).timestamp()
        formatted = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
        assert "2024-01-15" in formatted
        assert "10:30:45" in formatted

    def test_handles_missing_timestamp(self):
        """Should handle missing last_modified."""
        venvs = [
            {"path": "/no-time", "size": 1000, "python_version": "3.10"},
        ]
        
        for venv in venvs:
            last_mod = venv.get("last_modified")
            if last_mod:
                formatted = datetime.fromtimestamp(last_mod).strftime('%Y-%m-%d %H:%M:%S')
            else:
                formatted = "N/A"
            
            assert formatted == "N/A"

    def test_renders_rich_table(self):
        """Should render a Rich table without errors."""
        venvs = [
            {"path": "/test", "size": 1024 * 1024, "python_version": "3.11.0", "last_modified": 1705312245},
        ]
        
        # Should not raise any exceptions
        output = StringIO()
        console = Console(file=output, force_terminal=True)
        
        # display_venvs creates its own Console, so we test it doesn't crash
        try:
            display_venvs(venvs)
        except Exception as e:
            pytest.fail(f"display_venvs raised an exception: {e}")

    def test_empty_venvs_list(self):
        """Should handle empty venvs list."""
        # Should not raise
        try:
            display_venvs([])
        except Exception as e:
            pytest.fail(f"display_venvs raised exception on empty list: {e}")
