# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

`jellyfix` is a CLI tool (Python 3.14+, managed with `uv`) that renames media files for [Jellyfin](https://jellyfin.org/) compatibility. It uses [Typer](https://typer.tiangolo.com/) for the CLI and [Rich](https://rich.readthedocs.io/) for output.

## Commands

```bash
# Run tests (always use this form)
just ftest

# Lint + prek hooks (run BEFORE git add, auto-fixes in place)
just lint

# Lint + auto-stage changes (run before commit)
just lint-stage

# Codeberg issue management
bin/codeberg list
bin/codeberg create "Title" "Body"
bin/codeberg close <number>
bin/codeberg label <number> <label>

# Codeberg releases
just release-create <tag>
just release-list
```

To run a single test file or test function:
```bash
uv run pytest tests/test_cli.py -v
uv run pytest tests/test_cli.py::test_movies_single_result_auto -v
```

## Architecture

```
src/jellyfix/
├── cli.py      # Typer app — entry point, commands: rename, movies, set-key
├── patterns.py # TV filename pattern matching (SxxEyy, 1x01, etc.)
├── movies.py   # Movie filename parsing (extracts title + year)
├── tmdb.py     # TMDb HTTP client (search_movie via httpx)
└── config.py   # API key persistence (~/.config/jellyfix/config)
```

**Data flow for `rename`:** `cli.py` → `patterns.collect_renames()` → `patterns.apply_renames()`

**Data flow for `movies`:** `cli.py` → `movies.parse_movie_filename()` → `tmdb.search_movie()` → `patterns.apply_renames()`

**API key resolution:** `TMDB_API_KEY` env var takes priority over `~/.config/jellyfix/config` (set via `jellyfix set-key`).

## Testing

- Coverage must be 100% (`--cov-fail-under=100` in `pyproject.toml`)
- HTTP calls are mocked with `pytest-httpx` (`httpx_mock` fixture) — avoid `unittest.mock`
- CLI tests use `typer.testing.CliRunner`; pass `env={"TMDB_API_KEY": "key"}` to inject the key
- Tests live in `tests/`, one file per module

## Issue & Release Workflow

- **Issue tracker:** Codeberg (`bin/codeberg` script, requires `CODEBERG_API_TOKEN` in `.env`)
- **Task tracking:** `beans` CLI (config in `.beans.yml`, files in `.beans/`)
- **Releases:** `just release-create <tag>` — creates git tag, pushes, and publishes to Codeberg via API
- When completing work on an issue, add the release label with `bin/codeberg label <number> release`
- Never commit `.env`; add new env vars to `env.example` only

## Environment

Required in `.env` (see `env.example`):
- `CODEBERG_API_TOKEN` — for `bin/codeberg` and `just release-*` commands
- `TMDB_API_KEY` — alternative to `jellyfix set-key` for development
