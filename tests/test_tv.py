"""Tests for the tv module."""

import pytest

from jellyfix.tv import parse_tv_filename


@pytest.mark.parametrize(
    ("filename", "expected"),
    [
        ("Battlestar Galactica 1x01.mkv", ("Battlestar Galactica", 1, 1)),
        ("Show.S02E05.mkv", ("Show", 2, 5)),
        ("Show.s02e05.mkv", ("Show", 2, 5)),
        ("Show.01x01.mkv", ("Show", 1, 1)),
        ("Show.10x12.mkv", ("Show", 10, 12)),
        ("Breaking.Bad.S03E07.mkv", ("Breaking Bad", 3, 7)),
        ("My.Show.1x01.Episode.Title.mkv", ("My Show", 1, 1)),
    ],
)
def test_parse_tv_filename(filename: str, expected: tuple) -> None:
    assert parse_tv_filename(filename) == expected


@pytest.mark.parametrize(
    "filename",
    [
        "movie.mp4",
        "random_file.txt",
        "2016.mkv",
    ],
)
def test_parse_tv_filename_no_match(filename: str) -> None:
    assert parse_tv_filename(filename) is None


def test_parse_tv_filename_no_show_name() -> None:
    # Pattern at start of filename → no show name → None
    assert parse_tv_filename("S01E01.mkv") is None
