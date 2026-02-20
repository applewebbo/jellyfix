"""TV episode filename parsing for Jellyfin-compatible naming."""

import re

# Matches season/episode patterns: S01E01, s01e01, 1x01, 01x01
_SE_RE = re.compile(
    r"[Ss](\d{1,2})[Ee](\d{1,2})"  # S01E01 / s01e01
    r"|(\d{1,2})[xX](\d{2})",  # 1x01 / 01x01
)


def parse_tv_filename(filename: str) -> tuple[str, int, int] | None:
    """
    Extract show name, season and episode number from a TV filename.

    Returns (show_name, season, episode) or None if no pattern matched.

    Examples:
        "Battlestar Galactica 1x01.mkv"  -> ("Battlestar Galactica", 1, 1)
        "Show.S02E05.mkv"                -> ("Show", 2, 5)
        "movie.mp4"                      -> None
    """
    stem = re.sub(r"\.[^.]+$", "", filename)  # strip extension

    match = _SE_RE.search(stem)
    if not match:
        return None

    if match.group(1) is not None:
        # SxxEyy form
        season = int(match.group(1))
        episode = int(match.group(2))
    else:
        # NxNN form
        season = int(match.group(3))
        episode = int(match.group(4))

    # Everything before the pattern is the show name
    show_raw = stem[: match.start()]
    # Normalise dots/underscores and strip trailing separators
    show_name = re.sub(r"[._]", " ", show_raw)
    show_name = re.sub(r"\s+", " ", show_name).strip(" -")

    if not show_name:
        return None

    return show_name, season, episode
