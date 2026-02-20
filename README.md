# jellyfix

CLI tool to rename and reorganize media files for [Jellyfin](https://jellyfin.org/) compatibility.

Jellyfin relies on specific naming conventions to identify TV episodes and download correct metadata. `jellyfix` scans a directory and renames files to match those conventions automatically.

## Requirements

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)

## Installation

```bash
uv tool install git+https://codeberg.org/webbografico/jellyfix
```

After installation the `jellyfix` command is available globally.

## Usage

```
jellyfix [OPTIONS] DIRECTORY
```

### Arguments

| Argument    | Description                              |
|-------------|------------------------------------------|
| `DIRECTORY` | Directory containing media files to rename |

### Options

| Option              | Short | Description                              |
|---------------------|-------|------------------------------------------|
| `--dry-run`         | `-n`  | Show what would be renamed, without applying changes |
| `--recursive`       | `-r`  | Recurse into subdirectories              |
| `--help`            |       | Show help and exit                       |

## Examples

### Preview changes without renaming

```bash
jellyfix --dry-run /media/tv/BreakingBad
```

### Rename files in a directory

```bash
jellyfix /media/tv/BreakingBad
```

### Rename recursively across all subdirectories

```bash
jellyfix --recursive /media/tv/BreakingBad
```

## Supported naming patterns

`jellyfix` recognises common episode numbering formats and converts them to the `SXXEYY` standard required by Jellyfin.

| Input filename              | Output filename             |
|-----------------------------|-----------------------------|
| `Breaking.Bad.1x01.mkv`     | `Breaking.Bad.S01E01.mkv`   |
| `Breaking.Bad.1X01.mkv`     | `Breaking.Bad.S01E01.mkv`   |
| `Breaking.Bad.01x01.mkv`    | `Breaking.Bad.S01E01.mkv`   |
| `Breaking.Bad.10x12.mkv`    | `Breaking.Bad.S10E12.mkv`   |
| `Breaking.Bad.s01e01.mkv`   | `Breaking.Bad.S01E01.mkv`   |
| `Breaking.Bad.S01E01.mkv`   | *(unchanged, already correct)* |
| `movie.mp4`                 | *(unchanged, no match)*     |

Files that already use the correct `SXXEYY` format and files with no recognisable episode pattern are left untouched.

## License

MIT
