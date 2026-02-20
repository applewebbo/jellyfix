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
bin/codeberg check <number> "step text"
bin/codeberg close <number>
bin/codeberg label <number> <label>

# Codeberg releases
just release-create <tag> <previous_tag>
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
├── cli.py      # Typer app — commands: rename, movies, tv, set-key
├── patterns.py # TV filename pattern matching (SxxEyy, 1x01, etc.)
├── movies.py   # Movie filename parsing (extracts title + year)
├── tv.py       # TV filename parsing (extracts show name, season, episode)
├── tmdb.py     # TMDb HTTP client (search_movie, search_tv, get_episode)
└── config.py   # API key persistence (~/.config/jellyfix/config)
```

**Data flow for `rename`:** `cli.py` → `patterns.collect_renames()` → `patterns.apply_renames()`

**Data flow for `movies`:** `cli.py` → `movies.parse_movie_filename()` → `tmdb.search_movie()` → `patterns.apply_renames()`

**Data flow for `tv`:** `cli.py` → `tv.parse_tv_filename()` → `tmdb.search_tv()` → `tmdb.get_episode()` → `patterns.apply_renames()`

**Offline mode:** both `movies` and `tv` detect missing API key and fall back gracefully — `movies` renames from filename only, `tv` falls back to `collect_renames()` (pattern-only, same as `rename`).

**API key resolution:** `TMDB_API_KEY` env var takes priority over `~/.config/jellyfix/config` (set via `jellyfix set-key`).

## Testing

- Coverage must be 100% (`--cov-fail-under=100` in `pyproject.toml`)
- HTTP calls tested with `pytest-httpx` (`httpx_mock` fixture) — avoid `unittest.mock`
- CLI tests use `typer.testing.CliRunner`; pass `env={"TMDB_API_KEY": "key"}` to inject the key
- When testing offline mode (no API key), patch `jellyfix.cli.get_api_key` with `monkeypatch.setattr` to prevent reading the real config file
- Tests live in `tests/`, one file per module

## Pre-commit

prek is configured (`.pre-commit-config.yaml`) with: `trailing-whitespace`, `end-of-file-fixer`, `check-yaml`, `pyupgrade --py314-plus`, `ruff`, `ruff-format`, `pretty-format-toml`, `pretty-format-yaml`. The hook runs automatically on every commit via `.git/hooks/pre-commit`.

## Issue & Release Workflow

- **Issue tracker:** Codeberg (`bin/codeberg` script, requires `CODEBERG_API_TOKEN` in `.env`)
- **Task tracking:** `beans` CLI (config in `.beans.yml`, files in `.beans/`, archived in `.beans/archive/`)
- Before starting work: create a Codeberg issue with `bin/codeberg create`, link it in the bean
- Close issues automatically by including `fix #N` in the feature commit message (not via empty commits)
- **Releases:** `just release-create <tag> <previous_tag>` — creates git tag, pushes, and publishes to Codeberg via API
- Never commit `.env`; add new env vars to `env.example` only

## Environment

Required in `.env` (see `env.example`):
- `CODEBERG_API_TOKEN` — for `bin/codeberg` and `just release-*` commands
- `TMDB_API_KEY` — alternative to `jellyfix set-key` for development
