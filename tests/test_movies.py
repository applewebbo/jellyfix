"""Tests for movie filename parsing."""

import pytest

from jellyfix.movies import parse_movie_filename


@pytest.mark.parametrize(
    "filename, expected_title, expected_year",
    [
        # Dot-separated with year and quality tags
        ("Sully.2016.mp4", "Sully", 2016),
        ("The.Post.2017.mkv", "The Post", 2017),
        ("Apollo.13.1995.ITA-ENG.BDRip.720p.x265.mp4", "Apollo 13", 1995),
        ("La.Grande.Scommessa.2015.mp4", "La Grande Scommessa", 2015),
        # Space-separated with quality tags
        ("Flight 2012 BDRip ITA ENG 1080p x265.mp4", "Flight", 2012),
        # Year in parentheses
        ("Nonnas (2025) WebDl Rip 1080p H265 ita.mp4", "Nonnas", 2025),
        # Underscore-separated, no year
        ("Se_mi_lasci_ti_cancello.mp4", "Se mi lasci ti cancello", None),
        # No year, no quality tags
        ("La Grande Bellezza.mp4", "La Grande Bellezza", None),
        # Year in brackets
        ("L'albero Degli Zoccoli [1978].mp4", "L'albero Degli Zoccoli", 1978),
        # Bilingual title: everything before year is kept as-is
        (
            "Il.Coraggio.Della.Verita.Courage.Under.Fire.1996.BRRip.720p.mp4",
            "Il Coraggio Della Verita Courage Under Fire",
            1996,
        ),
    ],
)
def test_parse_movie_filename(
    filename: str, expected_title: str, expected_year: int | None
) -> None:
    title, year = parse_movie_filename(filename)
    assert title == expected_title
    assert year == expected_year
