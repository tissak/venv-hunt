# src/venv_hunt/display.py

from rich.console import Console
from rich.table import Table
from typing import List, Dict, Any
from datetime import datetime

def human_readable_size(size: int | float | None) -> str:
    """Converts bytes to a human-readable format."""
    if size is None:
        return "N/A"
    if size < 1024:
        return f"{size} B"
    elif size < 1024 * 1024:
        return f"{size / 1024:.2f} KB"
    elif size < 1024 * 1024 * 1024:
        return f"{size / (1024 * 1024):.2f} MB"
    else:
        return f"{size / (1024 * 1024 * 1024):.2f} GB"

def display_venvs(venvs: List[Dict[str, Any]], sort_by: str = "size"):
    """Displays the list of venvs in a rich table."""
    
    # Sort data
    venvs.sort(key=lambda x: x.get(sort_by, 0), reverse=True)

    table = Table(title="Virtual Environment Report")
    table.add_column("Path", style="cyan", no_wrap=True)
    table.add_column("Size", style="magenta", justify="right")
    table.add_column("Python Version", style="green")
    table.add_column("Last Modified", style="yellow")

    total_size = 0
    for venv in venvs:
        path = str(venv.get("path", "N/A"))
        size = venv.get("size")
        size_str = human_readable_size(size) if size is not None else "N/A"
        py_version = venv.get("python_version", "N/A")
        
        last_mod_timestamp = venv.get("last_modified")
        if last_mod_timestamp:
            last_mod_str = datetime.fromtimestamp(last_mod_timestamp).strftime('%Y-%m-%d %H:%M:%S')
        else:
            last_mod_str = "N/A"

        table.add_row(path, size_str, py_version, last_mod_str)
        if size:
            total_size += size

    console = Console()
    console.print(table)
    console.print(f"\n[bold]Total disk space used by found venvs:[/bold] [red]{human_readable_size(total_size)}[/red]")
