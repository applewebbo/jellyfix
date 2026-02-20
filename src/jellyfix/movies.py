"""Movie filename parsing for Jellyfin-compatible naming."""

import re
from pathlib import Path

# Matches year in bare or parenthesised/bracketed form
_YEAR_RE = re.compile(r"[\[(]?((19|20)\d{2})[\])]?")

# Matches quality/encoding tags and everything that follows them
_QUALITY_RE = re.compile(
    r"[\s\-_.]*\b(?:"
    r"\d{3,4}[pP]|4[Kk]|2160[pP]|"
    r"BD[Rr]ip|BRRip|WEB[Dd][Ll]?(?:\s*[Rr]ip)?|WEBRip|DVDRip|HDRip|HDTV|"
    r"x26[45]|[Hh]\.?26[45]|HEVC|AVC|[Xx]vi[Dd]|Div[Xx]|"
    r"AC3|DTS|AAC|TrueHD|Atmos|"
    r"(?:ITA|ENG|NOR|FRA|SPA|GER)(?:[-.](?:ITA|ENG|NOR|FRA|SPA|GER))*"
    r")\b.*$",
    re.IGNORECASE | re.DOTALL,
)


def parse_movie_filename(filename: str) -> tuple[str, int | None]:
    """
    Extract a clean title and optional year from a movie filename.

    Normalises dots and underscores to spaces, locates the year,
    and returns everything before it as the title.
    """
    stem = Path(filename).stem

    # Normalise separators
    stem = stem.replace("_", " ").replace(".", " ")

    # Find the year
    year_match = _YEAR_RE.search(stem)
    year = int(year_match.group(1)) if year_match else None

    title = stem[: year_match.start()] if year_match else _QUALITY_RE.sub("", stem)

    # Collapse whitespace and strip trailing separators
    title = re.sub(r"\s+", " ", title).strip(" -()[]")

    return title, year
