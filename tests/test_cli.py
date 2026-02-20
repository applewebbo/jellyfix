"""Tests for the CLI module."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from jellyfix.cli import app

runner = CliRunner()


@pytest.fixture()
def media_dir(tmp_path: Path) -> Path:
    """Create a temporary directory with sample media files."""
    files = [
        "Show.1x01.mkv",
        "Show.1x02.mkv",
        "Show.S02E01.mkv",  # already correct
        "movie.mp4",  # no episode pattern
    ]
    for name in files:
        (tmp_path / name).touch()
    return tmp_path


def test_rename_dry_run(media_dir: Path) -> None:
    result = runner.invoke(app, [str(media_dir), "--dry-run"])
    assert result.exit_code == 0
    assert "Show.S01E01.mkv" in result.output
    assert "Show.S01E02.mkv" in result.output
    assert "Dry run" in result.output
    # Files must not be renamed
    assert (media_dir / "Show.1x01.mkv").exists()
    assert (media_dir / "Show.1x02.mkv").exists()


def test_rename_applies(media_dir: Path) -> None:
    result = runner.invoke(app, [str(media_dir)])
    assert result.exit_code == 0
    assert (media_dir / "Show.S01E01.mkv").exists()
    assert (media_dir / "Show.S01E02.mkv").exists()
    assert not (media_dir / "Show.1x01.mkv").exists()
    assert not (media_dir / "Show.1x02.mkv").exists()
    # Already correct and no-match files untouched
    assert (media_dir / "Show.S02E01.mkv").exists()
    assert (media_dir / "movie.mp4").exists()


def test_rename_nothing_to_do(tmp_path: Path) -> None:
    (tmp_path / "Show.S01E01.mkv").touch()
    result = runner.invoke(app, [str(tmp_path)])
    assert result.exit_code == 0
    assert "Nothing to rename" in result.output


def test_rename_directory_not_found(tmp_path: Path) -> None:
    result = runner.invoke(app, [str(tmp_path / "nonexistent")])
    assert result.exit_code == 1
    assert "not found" in result.output


def test_rename_not_a_directory(tmp_path: Path) -> None:
    f = tmp_path / "file.mkv"
    f.touch()
    result = runner.invoke(app, [str(f)])
    assert result.exit_code == 1
    assert "Not a directory" in result.output


def test_rename_skips_hidden_files(tmp_path: Path) -> None:
    (tmp_path / "._Show.1x01.mkv").touch()
    (tmp_path / ".DS_Store").touch()
    (tmp_path / "Show.1x01.mkv").touch()

    result = runner.invoke(app, [str(tmp_path)])
    assert result.exit_code == 0
    # Only the real file is renamed, hidden files are untouched
    assert (tmp_path / "Show.S01E01.mkv").exists()
    assert (tmp_path / "._Show.1x01.mkv").exists()
    assert (tmp_path / ".DS_Store").exists()


def test_rename_recursive(tmp_path: Path) -> None:
    subdir = tmp_path / "Season 1"
    subdir.mkdir()
    (subdir / "Show.1x01.mkv").touch()
    (tmp_path / "Show.1x02.mkv").touch()

    result = runner.invoke(app, [str(tmp_path), "--recursive"])
    assert result.exit_code == 0
    assert (subdir / "Show.S01E01.mkv").exists()
    assert (tmp_path / "Show.S01E02.mkv").exists()
