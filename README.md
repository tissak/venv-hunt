# venv-hunt

A CLI tool to find and analyze disk usage of Python virtual environments.

## Installation

```bash
uv sync
```

Or install from source:

```bash
uv pip install -e .
```

## Usage

Scan for virtual environments:

```bash
uv run venv-hunt [PATHS]...
```

**Examples:**

```bash
# Scan current directory
uv run venv-hunt .

# Scan multiple directories
uv run venv-hunt ~/projects ~/work

# Scan default paths (from config)
uv run venv-hunt
```

## Output

Displays a table with:

| Column | Description |
|--------|-------------|
| Path | Location of the virtual environment |
| Size | Disk usage (human-readable) |
| Python Version | Python version from `pyvenv.cfg` |
| Last Modified | Most recent file modification time |

Also shows total disk space used by all found environments.

## Configuration

Default scan paths can be configured in `~/.config/venv-hunt/config.toml`:

```toml
scan_paths = [
    "~/projects",
    "~/work",
]
```

## Requirements

- Python >= 3.11
- [uv](https://docs.astral.sh/uv/) package manager
