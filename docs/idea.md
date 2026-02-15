# Venv Hunt: Project Plan

## Overview
A command-line interface (CLI) tool designed to scan development folders for Python virtual environments (`venv`), analyze their disk space usage, and provide a clear, actionable report.

## Core Features
- **Detection**: Recursively scans specified directories to find Python virtual environments, specifically looking for `venv` and `.venv` folder names.
- **Analysis**: For each `venv` found, it calculates the total disk space consumed.
- **Metadata Reporting**: Gathers and displays key metadata:
    - Last modified date to identify stale environments.
    - Python version used to create the environment.
- **Output Format**: Presents the findings in a rich, sortable CLI table for easy review.
- **Sorting**: Defaults to sorting results by disk usage in descending order, highlighting the largest environments first.

## Technical Specifications
- **Language**: Python (3.11+)
- **Primary Libraries**:
    - `rich`: For generating colorful, well-structured CLI tables.
    - `typer`: For creating a clean, modern command-line interface with argument parsing.
    - `tomllib`: For parsing the TOML configuration file (standard in Python 3.11+).

## Command-Line Interface (CLI)
The tool will be operated via the `venv-hunt` command:
```bash
# Scan default paths specified in the config file
venv-hunt

# Scan a specific directory instead of the defaults
venv-hunt ~/path/to/projects

# Change the sort order to last modified date
venv-hunt --sort date

# Filter results to only show venvs larger than a certain size
venv-hunt --min-size 100MB

# Output the report in JSON format for scripting or integration
venv-hunt --json
```

## Configuration
- A `config.toml` file will be used to define default scan paths, making it easy to run the tool without repetitive CLI arguments.

## Proposed File Structure
```
venv_hunt/
├── src/venv_hunt/
│   ├── __init__.py
│   ├── cli.py        # Main CLI application logic (Typer)
│   ├── scanner.py    # Core logic for finding and analyzing venvs
│   ├── display.py    # Logic for formatting and printing the output table (Rich)
│   └── config.py     # Handles loading and parsing the TOML config
├── pyproject.toml    # Project metadata and dependencies
└── README.md         # Project documentation
```
