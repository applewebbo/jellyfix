"""Tests for the config module."""

from pathlib import Path

from jellyfix.config import get_api_key, set_api_key


def test_get_api_key_missing_file(tmp_path: Path) -> None:
    assert get_api_key(tmp_path / "config") is None


def test_get_api_key_empty_value(tmp_path: Path) -> None:
    config = tmp_path / "config"
    config.write_text("[tmdb]\napi_key =\n")
    assert get_api_key(config) is None


def test_set_and_get_api_key(tmp_path: Path) -> None:
    config = tmp_path / "config"
    set_api_key("abc123", config_dir=tmp_path, config_file=config)
    assert get_api_key(config) == "abc123"


def test_set_api_key_creates_directory(tmp_path: Path) -> None:
    config_dir = tmp_path / "jellyfix"
    config_file = config_dir / "config"
    set_api_key("abc123", config_dir=config_dir, config_file=config_file)
    assert config_file.exists()


def test_set_api_key_overwrites_existing(tmp_path: Path) -> None:
    config = tmp_path / "config"
    set_api_key("first", config_dir=tmp_path, config_file=config)
    set_api_key("second", config_dir=tmp_path, config_file=config)
    assert get_api_key(config) == "second"
