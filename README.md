# jellyfix

CLI tool to rename and reorganize media files for [Jellyfin](https://jellyfin.org/) compatibility.

Jellyfin relies on specific naming conventions to identify TV episodes and movies and download correct metadata. `jellyfix` scans a directory and renames files to match those conventions automatically.

## Requirements

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)

## Installation

```bash
uv tool install git+https://codeberg.org/webbografico/jellyfix
```

After installation the `jellyfix` command is available globally.

---

## Commands

### `jellyfix set-key` — Save TMDb API key

```bash
jellyfix set-key YOUR_API_KEY
```

Stores the key in `~/.config/jellyfix/config`. Run this once after installation — no need to set environment variables.

---

### `jellyfix rename` — TV episodes

Renames TV episode files to the `SXXEYY` format required by Jellyfin.

```
jellyfix rename [OPTIONS] DIRECTORY
```

| Option        | Short | Description                                          |
|---------------|-------|------------------------------------------------------|
| `--dry-run`   | `-n`  | Show what would be renamed, without applying changes |
| `--recursive` | `-r`  | Recurse into subdirectories                          |
| `--help`      |       | Show help and exit                                   |

#### Examples

```bash
# Preview changes
jellyfix rename --dry-run /media/tv/BreakingBad

# Rename files
jellyfix rename /media/tv/BreakingBad

# Rename recursively across all subdirectories
jellyfix rename --recursive /media/tv/BreakingBad
```

#### Supported patterns

| Input filename              | Output filename                  |
|-----------------------------|----------------------------------|
| `Breaking.Bad.1x01.mkv`     | `Breaking.Bad.S01E01.mkv`        |
| `Breaking.Bad.1X01.mkv`     | `Breaking.Bad.S01E01.mkv`        |
| `Breaking.Bad.01x01.mkv`    | `Breaking.Bad.S01E01.mkv`        |
| `Breaking.Bad.10x12.mkv`    | `Breaking.Bad.S10E12.mkv`        |
| `Breaking.Bad.s01e01.mkv`   | `Breaking.Bad.S01E01.mkv`        |
| `Breaking.Bad.S01E01.mkv`   | *(unchanged, already correct)*   |
| `movie.mp4`                 | *(unchanged, no pattern match)*  |

---

### `jellyfix movies` — Movies (TMDb lookup)

Renames movie files using [TMDb](https://www.themoviedb.org/) metadata. Parses the filename to extract a title and year, queries TMDb, and renames to the `Title (Year).ext` format expected by Jellyfin.

#### Setup

Register for a free TMDb API key at [themoviedb.org](https://www.themoviedb.org) → Settings → API, then save it once with:

```bash
jellyfix set-key your_api_key_here
```

The key is stored in `~/.config/jellyfix/config` and read automatically on every subsequent run. Alternatively, export it in your shell session:

```bash
export TMDB_API_KEY=your_api_key_here
```

The environment variable takes priority over the config file if both are set.

#### Usage

```
jellyfix movies [OPTIONS] DIRECTORY
```

| Option        | Short | Description                                          |
|---------------|-------|------------------------------------------------------|
| `--dry-run`   | `-n`  | Show what would be renamed, without applying changes |
| `--recursive` | `-r`  | Recurse into subdirectories                          |
| `--language`  | `-l`  | TMDb language code (default: `it-IT`)                |
| `--auto`      |       | Always pick the first TMDb result without prompting  |
| `--help`      |       | Show help and exit                                   |

#### Examples

```bash
# Interactive mode: choose among TMDb results when ambiguous
jellyfix movies /media/movies

# Auto mode: always pick the first result
jellyfix movies --auto /media/movies

# Preview changes without renaming
jellyfix movies --auto --dry-run /media/movies

# Use English titles
jellyfix movies --auto --language en-US /media/movies
```

#### How it works

| Input filename                              | TMDb result          | Output filename         |
|---------------------------------------------|----------------------|-------------------------|
| `Sully.2016.mp4`                            | Sully (2016)         | `Sully (2016).mp4`      |
| `La.Grande.Scommessa.2015.mp4`              | La grande scommessa  | `La grande scommessa (2015).mp4` |
| `Flight 2012 BDRip 1080p x265.mp4`          | Flight (2012)        | `Flight (2012).mp4`     |
| `Se_mi_lasci_ti_cancello.mp4`               | search by title only | `Eternal Sunshine of the Spotless Mind (2004).mp4` |

When TMDb returns multiple candidates, `jellyfix movies` shows a numbered list and lets you pick. Use `--auto` to skip the prompt and always take the first result. Files with no TMDb match are skipped with a warning.

#### Offline mode

If no API key is configured (neither `TMDB_API_KEY` nor `jellyfix set-key`), the command runs in **offline mode**: it renames files using only filename parsing, without contacting TMDb.

| Input filename                 | Output filename (offline)        |
|--------------------------------|----------------------------------|
| `Sully.2016.mp4`               | `Sully (2016).mp4`               |
| `La.Grande.Scommessa.2015.mp4` | `La Grande Scommessa (2015).mp4` |
| `Inception.mp4`                | `Inception.mp4` *(unchanged)*    |

---

### `jellyfix tv` — TV episodes with TMDb titles

Renames TV episode files adding the official episode title from [TMDb](https://www.themoviedb.org/).

```
Battlestar.Galactica.1x01.mkv
→ Battlestar Galactica S01E01 - 33 Minutes.mkv
```

Output format: `{Show Name} S{XX}E{YY} - {Episode Title}.ext`

#### Setup

Same API key used by `jellyfix movies` — run `jellyfix set-key YOUR_KEY` once.

#### Usage

```
jellyfix tv [OPTIONS] DIRECTORY
```

| Option        | Short | Description                                           |
|---------------|-------|-------------------------------------------------------|
| `--dry-run`   | `-n`  | Show what would be renamed, without applying changes  |
| `--recursive` | `-r`  | Recurse into subdirectories                           |
| `--language`  | `-l`  | TMDb language code (default: `it-IT`)                 |
| `--auto`      |       | Always pick the first TMDb result without prompting   |
| `--show`      |       | Override show name used for TMDb search               |
| `--help`      |       | Show help and exit                                    |

#### Examples

```bash
# Preview changes
jellyfix tv --dry-run /media/tv/BattlestarGalactica

# Rename with auto-selection
jellyfix tv --auto /media/tv/BattlestarGalactica

# Use English titles
jellyfix tv --auto --language en-US /media/tv/BattlestarGalactica

# Override show name when filename is ambiguous
jellyfix tv --auto --show "Battlestar Galactica" /media/tv/BSG
```

#### Supported input patterns

| Input filename                       | Output filename                                 |
|--------------------------------------|-------------------------------------------------|
| `Battlestar.Galactica.1x01.mkv`      | `Battlestar Galactica S01E01 - 33 Minutes.mkv`  |
| `Breaking.Bad.S03E07.mkv`            | `Breaking Bad S03E07 - One Minute.mkv`          |
| `Show.s02e05.mkv`                    | `Show S02E05 - Episode Title.mkv`               |

When TMDb returns multiple shows, `jellyfix tv` shows a numbered list and lets you pick once per show (all episodes of the same show reuse the selection). Use `--auto` to always take the first result.

#### Offline mode

Without an API key the command falls back to the same pattern-only renaming as `jellyfix rename` (`1x01` → `S01E01`), without contacting TMDb.

---

## Notes

- Hidden files (`._*`, `.DS_Store`) are always skipped.
- Files that already have the correct name are left untouched.

## License

MIT
