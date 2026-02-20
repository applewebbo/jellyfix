"""User configuration stored in ~/.config/jellyfix/config."""

import configparser
from pathlib import Path

_CONFIG_DIR = Path.home() / ".config" / "jellyfix"
_CONFIG_FILE = _CONFIG_DIR / "config"


def get_api_key(config_file: Path = _CONFIG_FILE) -> str | None:
    """Read TMDB API key from config file. Returns None if not set."""
    if not config_file.exists():
        return None
    cp = configparser.ConfigParser()
    cp.read(config_file)
    return cp.get("tmdb", "api_key", fallback=None) or None


def set_api_key(
    api_key: str,
    config_dir: Path = _CONFIG_DIR,
    config_file: Path = _CONFIG_FILE,
) -> None:
    """Write TMDB API key to config file, creating the directory if needed."""
    config_dir.mkdir(parents=True, exist_ok=True)
    cp = configparser.ConfigParser()
    if config_file.exists():
        cp.read(config_file)
    if "tmdb" not in cp:
        cp["tmdb"] = {}
    cp["tmdb"]["api_key"] = api_key
    with config_file.open("w") as f:
        cp.write(f)
