"""Tests for the pattern matching and transformation module."""

import pytest

from jellyfix.patterns import transform_filename


@pytest.mark.parametrize(
    "filename, expected",
    [
        # SxEE format - single digit season
        ("Show.1x01.mkv", "Show.S01E01.mkv"),
        ("Show.1x01.avi", "Show.S01E01.avi"),
        ("Show.2x05.mkv", "Show.S02E05.mkv"),
        # SxEE format - two digit season
        ("Show.10x12.mkv", "Show.S10E12.mkv"),
        ("Show.01x01.mkv", "Show.S01E01.mkv"),
        # Uppercase X separator
        ("Show.1X01.mkv", "Show.S01E01.mkv"),
        # Lowercase s/e - normalize to uppercase
        ("Show.s01e01.mkv", "Show.S01E01.mkv"),
        ("Show.s02e05.mkv", "Show.S02E05.mkv"),
        # Already correct S01E01 - no change
        ("Show.S01E01.mkv", None),
        ("Show.S10E12.mkv", None),
        # No match
        ("movie.mkv", None),
        ("random_file.txt", None),
    ],
)
def test_transform_filename(filename: str, expected: str | None) -> None:
    assert transform_filename(filename) == expected
