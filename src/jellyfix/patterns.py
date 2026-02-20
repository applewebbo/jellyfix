"""Pattern matching and transformation for Jellyfin-compatible file naming."""

import re
from pathlib import Path

# Patterns ordered by specificity (most specific first).
# Each tuple is (regex_pattern, replacement_template).
_PATTERNS: list[tuple[str, str]] = [
    # Already correct: S01E01 or s01e01 -> normalize to uppercase S01E01
    (r"[Ss](\d{1,2})[Ee](\d{1,2})", r"S\1E\2"),
    # Two-digit season: 01x01 (must come before single-digit variant)
    (r"(\d{2})[xX](\d{2})", r"S\1E\2"),
    # Single-digit season: 1x01
    (r"(\d{1})[xX](\d{2})", r"S0\1E\2"),
]


def transform_filename(filename: str) -> str | None:
    """
    Transform a filename to Jellyfin-compatible episode naming.

    Returns the transformed filename, or None if no pattern matched or
    the filename is already correctly formatted.
    """
    path = Path(filename)
    stem = path.stem
    suffix = path.suffix

    for pattern, replacement in _PATTERNS:
        new_stem, count = re.subn(pattern, replacement, stem)
        if count > 0:
            if new_stem == stem:
                # Pattern matched but result is identical (already correct)
                return None
            return new_stem + suffix

    return None


def collect_renames(
    directory: Path, recursive: bool = False
) -> list[tuple[Path, Path]]:
    """
    Collect (source, destination) rename pairs for files in directory.

    Returns a list of (original_path, new_path) tuples for files that need renaming.
    """
    renames: list[tuple[Path, Path]] = []
    glob_pattern = "**/*" if recursive else "*"

    for file_path in sorted(directory.glob(glob_pattern)):
        if not file_path.is_file():
            continue
        if file_path.name.startswith("."):
            continue
        new_name = transform_filename(file_path.name)
        if new_name and new_name != file_path.name:
            renames.append((file_path, file_path.parent / new_name))

    return renames


def apply_renames(renames: list[tuple[Path, Path]]) -> list[tuple[Path, Path]]:
    """
    Apply rename operations.

    Returns the list of successfully renamed pairs.
    """
    done: list[tuple[Path, Path]] = []
    for src, dst in renames:
        src.rename(dst)
        done.append((src, dst))
    return done
