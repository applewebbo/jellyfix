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


# ---------------------------------------------------------------------------
# rename subcommand
# ---------------------------------------------------------------------------


def test_rename_dry_run(media_dir: Path) -> None:
    result = runner.invoke(app, ["rename", str(media_dir), "--dry-run"])
    assert result.exit_code == 0
    assert "Show.S01E01.mkv" in result.output
    assert "Show.S01E02.mkv" in result.output
    assert "Dry run" in result.output
    assert (media_dir / "Show.1x01.mkv").exists()
    assert (media_dir / "Show.1x02.mkv").exists()


def test_rename_applies(media_dir: Path) -> None:
    result = runner.invoke(app, ["rename", str(media_dir)])
    assert result.exit_code == 0
    assert (media_dir / "Show.S01E01.mkv").exists()
    assert (media_dir / "Show.S01E02.mkv").exists()
    assert not (media_dir / "Show.1x01.mkv").exists()
    assert not (media_dir / "Show.1x02.mkv").exists()
    assert (media_dir / "Show.S02E01.mkv").exists()
    assert (media_dir / "movie.mp4").exists()


def test_rename_nothing_to_do(tmp_path: Path) -> None:
    (tmp_path / "Show.S01E01.mkv").touch()
    result = runner.invoke(app, ["rename", str(tmp_path)])
    assert result.exit_code == 0
    assert "Nothing to rename" in result.output


def test_rename_directory_not_found(tmp_path: Path) -> None:
    result = runner.invoke(app, ["rename", str(tmp_path / "nonexistent")])
    assert result.exit_code == 1
    assert "not found" in result.output


def test_rename_not_a_directory(tmp_path: Path) -> None:
    f = tmp_path / "file.mkv"
    f.touch()
    result = runner.invoke(app, ["rename", str(f)])
    assert result.exit_code == 1
    assert "Not a directory" in result.output


def test_rename_skips_hidden_files(tmp_path: Path) -> None:
    (tmp_path / "._Show.1x01.mkv").touch()
    (tmp_path / ".DS_Store").touch()
    (tmp_path / "Show.1x01.mkv").touch()

    result = runner.invoke(app, ["rename", str(tmp_path)])
    assert result.exit_code == 0
    assert (tmp_path / "Show.S01E01.mkv").exists()
    assert (tmp_path / "._Show.1x01.mkv").exists()
    assert (tmp_path / ".DS_Store").exists()


def test_rename_recursive(tmp_path: Path) -> None:
    subdir = tmp_path / "Season 1"
    subdir.mkdir()
    (subdir / "Show.1x01.mkv").touch()
    (tmp_path / "Show.1x02.mkv").touch()

    result = runner.invoke(app, ["rename", str(tmp_path), "--recursive"])
    assert result.exit_code == 0
    assert (subdir / "Show.S01E01.mkv").exists()
    assert (tmp_path / "Show.S01E02.mkv").exists()


# ---------------------------------------------------------------------------
# movies subcommand
# ---------------------------------------------------------------------------

_TMDB_SINGLE = {"results": [{"title": "Sully", "release_date": "2016-09-08", "id": 1}]}
_TMDB_MULTI = {
    "results": [
        {"title": "Flight", "release_date": "2012-11-02", "id": 2},
        {"title": "Flight of the Phoenix", "release_date": "2004-12-17", "id": 3},
    ]
}
_TMDB_EMPTY = {"results": []}


def test_movies_no_api_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("jellyfix.cli.get_api_key", lambda: None)
    (tmp_path / "Sully.2016.mp4").touch()
    result = runner.invoke(app, ["movies", str(tmp_path)], env={"TMDB_API_KEY": ""})
    assert result.exit_code == 0
    assert "offline mode" in result.output
    assert (tmp_path / "Sully (2016).mp4").exists()


def test_movies_offline_with_year(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("jellyfix.cli.get_api_key", lambda: None)
    (tmp_path / "La.Grande.Scommessa.2015.mp4").touch()
    result = runner.invoke(app, ["movies", str(tmp_path)], env={"TMDB_API_KEY": ""})
    assert result.exit_code == 0
    assert (tmp_path / "La Grande Scommessa (2015).mp4").exists()


def test_movies_offline_without_year(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("jellyfix.cli.get_api_key", lambda: None)
    (tmp_path / "Inception.mp4").touch()
    result = runner.invoke(app, ["movies", str(tmp_path)], env={"TMDB_API_KEY": ""})
    assert result.exit_code == 0
    assert (tmp_path / "Inception.mp4").exists()  # already correct, no rename needed


def test_movies_directory_not_found(tmp_path: Path) -> None:
    result = runner.invoke(
        app, ["movies", str(tmp_path / "nonexistent")], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 1
    assert "not found" in result.output


def test_movies_not_a_directory(tmp_path: Path) -> None:
    f = tmp_path / "Sully.2016.mp4"
    f.touch()
    result = runner.invoke(app, ["movies", str(f)], env={"TMDB_API_KEY": "key"})
    assert result.exit_code == 1
    assert "Not a directory" in result.output


def test_movies_single_result_auto(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Sully.2016.mp4").touch()
    httpx_mock.add_response(json=_TMDB_SINGLE)

    result = runner.invoke(
        app, ["movies", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert (tmp_path / "Sully (2016).mp4").exists()
    assert not (tmp_path / "Sully.2016.mp4").exists()


def test_movies_dry_run(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Sully.2016.mp4").touch()
    httpx_mock.add_response(json=_TMDB_SINGLE)

    result = runner.invoke(
        app,
        ["movies", str(tmp_path), "--auto", "--dry-run"],
        env={"TMDB_API_KEY": "key"},
    )
    assert result.exit_code == 0
    assert "Dry run" in result.output
    assert (tmp_path / "Sully.2016.mp4").exists()


def test_movies_no_results(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Sully.2016.mp4").touch()
    httpx_mock.add_response(json=_TMDB_EMPTY)

    result = runner.invoke(
        app, ["movies", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert "No results" in result.output
    assert "Nothing to rename" in result.output


def test_movies_nothing_to_rename_already_correct(tmp_path: Path, httpx_mock) -> None:
    # File already has the correct name
    (tmp_path / "Sully (2016).mp4").touch()
    httpx_mock.add_response(json=_TMDB_SINGLE)

    result = runner.invoke(
        app, ["movies", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert "Nothing to rename" in result.output


def test_movies_interactive_choose_first(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Flight.2012.mp4").touch()
    httpx_mock.add_response(json=_TMDB_MULTI)

    result = runner.invoke(
        app, ["movies", str(tmp_path)], env={"TMDB_API_KEY": "key"}, input="1\n"
    )
    assert result.exit_code == 0
    assert (tmp_path / "Flight (2012).mp4").exists()


def test_movies_interactive_skip(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Flight.2012.mp4").touch()
    httpx_mock.add_response(json=_TMDB_MULTI)

    result = runner.invoke(
        app, ["movies", str(tmp_path)], env={"TMDB_API_KEY": "key"}, input="0\n"
    )
    assert result.exit_code == 0
    assert "Nothing to rename" in result.output
    assert (tmp_path / "Flight.2012.mp4").exists()


def test_movies_tmdb_error(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Sully.2016.mp4").touch()
    httpx_mock.add_response(status_code=500)

    result = runner.invoke(
        app, ["movies", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert "Warning" in result.output
    assert "Nothing to rename" in result.output


def test_movies_skips_file_with_empty_title(tmp_path: Path) -> None:
    # A filename where parsing yields an empty title (only a year, no title text)
    (tmp_path / "2016.mp4").touch()
    result = runner.invoke(
        app, ["movies", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert "Nothing to rename" in result.output


def test_set_key(tmp_path: Path) -> None:
    result = runner.invoke(app, ["set-key", "mykey123"])
    assert result.exit_code == 0
    assert "saved" in result.output


def test_movies_skips_hidden_files(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "._Sully.2016.mp4").touch()
    (tmp_path / "Sully.2016.mp4").touch()
    httpx_mock.add_response(json=_TMDB_SINGLE)

    result = runner.invoke(
        app, ["movies", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert (tmp_path / "Sully (2016).mp4").exists()
    assert (tmp_path / "._Sully.2016.mp4").exists()


# ---------------------------------------------------------------------------
# tv subcommand
# ---------------------------------------------------------------------------

_TV_SINGLE = {"results": [{"name": "Battlestar Galactica", "id": 1}]}
_TV_MULTI = {
    "results": [
        {"name": "Battlestar Galactica", "id": 1},
        {"name": "Battlestar Galactica (1978)", "id": 2},
    ]
}
_TV_EMPTY = {"results": []}
_EPISODE = {"name": "33 Minutes"}


def test_tv_no_api_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("jellyfix.cli.get_api_key", lambda: None)
    (tmp_path / "Show.1x01.mkv").touch()
    result = runner.invoke(app, ["tv", str(tmp_path)], env={"TMDB_API_KEY": ""})
    assert result.exit_code == 0
    assert "offline mode" in result.output
    assert (tmp_path / "Show.S01E01.mkv").exists()


def test_tv_no_api_key_nothing_to_rename(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("jellyfix.cli.get_api_key", lambda: None)
    (tmp_path / "movie.mp4").touch()
    result = runner.invoke(app, ["tv", str(tmp_path)], env={"TMDB_API_KEY": ""})
    assert result.exit_code == 0
    assert "Nothing to rename" in result.output


def test_tv_no_api_key_dry_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("jellyfix.cli.get_api_key", lambda: None)
    (tmp_path / "Show.1x01.mkv").touch()
    result = runner.invoke(
        app, ["tv", str(tmp_path), "--dry-run"], env={"TMDB_API_KEY": ""}
    )
    assert result.exit_code == 0
    assert "Dry run" in result.output
    assert (tmp_path / "Show.1x01.mkv").exists()


def test_tv_directory_not_found(tmp_path: Path) -> None:
    result = runner.invoke(
        app, ["tv", str(tmp_path / "nonexistent")], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 1
    assert "not found" in result.output


def test_tv_not_a_directory(tmp_path: Path) -> None:
    f = tmp_path / "Show.1x01.mkv"
    f.touch()
    result = runner.invoke(app, ["tv", str(f)], env={"TMDB_API_KEY": "key"})
    assert result.exit_code == 1
    assert "Not a directory" in result.output


def test_tv_single_result_auto(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Battlestar.Galactica.1x01.mkv").touch()
    httpx_mock.add_response(json=_TV_SINGLE)
    httpx_mock.add_response(json=_EPISODE)

    result = runner.invoke(
        app, ["tv", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert (tmp_path / "Battlestar Galactica S01E01 - 33 Minutes.mkv").exists()


def test_tv_dry_run(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Battlestar.Galactica.1x01.mkv").touch()
    httpx_mock.add_response(json=_TV_SINGLE)
    httpx_mock.add_response(json=_EPISODE)

    result = runner.invoke(
        app, ["tv", str(tmp_path), "--auto", "--dry-run"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert "Dry run" in result.output
    assert (tmp_path / "Battlestar.Galactica.1x01.mkv").exists()


def test_tv_no_tv_files(tmp_path: Path) -> None:
    (tmp_path / "movie.mp4").touch()
    result = runner.invoke(
        app, ["tv", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert "Nothing to rename" in result.output


def test_tv_no_results(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Unknown.Show.1x01.mkv").touch()
    httpx_mock.add_response(json=_TV_EMPTY)

    result = runner.invoke(
        app, ["tv", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert "No results" in result.output
    assert "Nothing to rename" in result.output


def test_tv_episode_not_found(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Battlestar.Galactica.1x99.mkv").touch()
    httpx_mock.add_response(json=_TV_SINGLE)
    httpx_mock.add_response(status_code=404)

    result = runner.invoke(
        app, ["tv", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert "Episode not found" in result.output
    assert "Nothing to rename" in result.output


def test_tv_tmdb_search_error(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Battlestar.Galactica.1x01.mkv").touch()
    httpx_mock.add_response(status_code=500)

    result = runner.invoke(
        app, ["tv", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert "Warning" in result.output
    assert "Nothing to rename" in result.output


def test_tv_tmdb_episode_error(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Battlestar.Galactica.1x01.mkv").touch()
    httpx_mock.add_response(json=_TV_SINGLE)
    httpx_mock.add_response(status_code=500)

    result = runner.invoke(
        app, ["tv", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert "Warning" in result.output
    assert "Nothing to rename" in result.output


def test_tv_interactive_choose(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Battlestar.Galactica.1x01.mkv").touch()
    httpx_mock.add_response(json=_TV_MULTI)
    httpx_mock.add_response(json=_EPISODE)

    result = runner.invoke(
        app, ["tv", str(tmp_path)], env={"TMDB_API_KEY": "key"}, input="1\n"
    )
    assert result.exit_code == 0
    assert (tmp_path / "Battlestar Galactica S01E01 - 33 Minutes.mkv").exists()


def test_tv_interactive_skip(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Battlestar.Galactica.1x01.mkv").touch()
    httpx_mock.add_response(json=_TV_MULTI)

    result = runner.invoke(
        app, ["tv", str(tmp_path)], env={"TMDB_API_KEY": "key"}, input="0\n"
    )
    assert result.exit_code == 0
    assert "Nothing to rename" in result.output


def test_tv_show_cache_reused(tmp_path: Path, httpx_mock) -> None:
    # Two episodes of same show: search_tv called once, get_episode twice
    (tmp_path / "Battlestar.Galactica.1x01.mkv").touch()
    (tmp_path / "Battlestar.Galactica.1x02.mkv").touch()
    httpx_mock.add_response(json=_TV_SINGLE)  # search_tv (once)
    httpx_mock.add_response(json={"name": "33 Minutes"})  # episode 1
    httpx_mock.add_response(json={"name": "Water"})  # episode 2

    result = runner.invoke(
        app, ["tv", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert (tmp_path / "Battlestar Galactica S01E01 - 33 Minutes.mkv").exists()
    assert (tmp_path / "Battlestar Galactica S01E02 - Water.mkv").exists()


def test_tv_show_option_override(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "BSG.1x01.mkv").touch()
    httpx_mock.add_response(json=_TV_SINGLE)
    httpx_mock.add_response(json=_EPISODE)

    result = runner.invoke(
        app,
        ["tv", str(tmp_path), "--auto", "--show", "Battlestar Galactica"],
        env={"TMDB_API_KEY": "key"},
    )
    assert result.exit_code == 0
    assert (tmp_path / "BSG S01E01 - 33 Minutes.mkv").exists()


def test_tv_interactive_skip_caches_none(tmp_path: Path, httpx_mock) -> None:
    # Two episodes of same show skipped interactively: search_tv called once
    (tmp_path / "Battlestar.Galactica.1x01.mkv").touch()
    (tmp_path / "Battlestar.Galactica.1x02.mkv").touch()
    httpx_mock.add_response(json=_TV_MULTI)  # search_tv (once)

    result = runner.invoke(
        app, ["tv", str(tmp_path)], env={"TMDB_API_KEY": "key"}, input="0\n"
    )
    assert result.exit_code == 0
    assert "Nothing to rename" in result.output


def test_tv_already_correct(tmp_path: Path, httpx_mock) -> None:
    (tmp_path / "Battlestar Galactica S01E01 - 33 Minutes.mkv").touch()
    httpx_mock.add_response(json=_TV_SINGLE)
    httpx_mock.add_response(json=_EPISODE)

    result = runner.invoke(
        app, ["tv", str(tmp_path), "--auto"], env={"TMDB_API_KEY": "key"}
    )
    assert result.exit_code == 0
    assert "Nothing to rename" in result.output
