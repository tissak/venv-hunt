# src/venv_hunt/cli.py

import typer
from pathlib import Path
from typing import List
from .config import get_scan_paths
from .display import display_venvs
from .scanner import analyze_venvs

app = typer.Typer()

@app.command()
def main(
    scan_paths: List[Path] = typer.Argument(
        None, help="Paths to scan for virtual environments. Defaults to paths in config."
    ),
):
    """
    Finds and analyzes Python virtual environments in the specified paths.
    """
    paths_to_scan = scan_paths
    if not paths_to_scan:
        paths_to_scan = get_scan_paths()
        if not paths_to_scan:
            typer.echo("No scan paths provided or configured. Please specify a path.")
            raise typer.Exit(code=1)

    typer.echo(f"Scanning in: {[str(p) for p in paths_to_scan]}...")
    
    found_venvs = analyze_venvs(paths_to_scan)
    
    if not found_venvs:
        typer.echo("No virtual environments found.")
        raise typer.Exit()

    display_venvs(found_venvs)

if __name__ == "__main__":
    app()
