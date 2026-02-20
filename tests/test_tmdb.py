"""Tests for TMDb API functions."""

import httpx
import pytest

from jellyfix.tmdb import get_episode, search_tv

_TV_RESULTS = {
    "results": [
        {"name": "Battlestar Galactica", "id": 1},
        {"name": "Battlestar Galactica (1978)", "id": 2},
    ]
}
_TV_SINGLE = {"results": [{"name": "Breaking Bad", "id": 42}]}
_TV_EMPTY = {"results": []}

_EPISODE = {"name": "33 Minutes", "season_number": 1, "episode_number": 1}


def test_search_tv_returns_results(httpx_mock) -> None:
    httpx_mock.add_response(json=_TV_RESULTS)
    results = search_tv("Battlestar Galactica", "key")
    assert len(results) == 2
    assert results[0] == {"name": "Battlestar Galactica", "id": 1}


def test_search_tv_empty(httpx_mock) -> None:
    httpx_mock.add_response(json=_TV_EMPTY)
    results = search_tv("Unknown Show XYZ", "key")
    assert results == []


def test_search_tv_http_error(httpx_mock) -> None:
    httpx_mock.add_response(status_code=401)
    with pytest.raises(httpx.HTTPStatusError):
        search_tv("Any Show", "badkey")


def test_get_episode_returns_title(httpx_mock) -> None:
    httpx_mock.add_response(json=_EPISODE)
    title = get_episode(1, 1, 1, "key")
    assert title == "33 Minutes"


def test_get_episode_not_found(httpx_mock) -> None:
    httpx_mock.add_response(status_code=404)
    title = get_episode(1, 99, 99, "key")
    assert title is None


def test_get_episode_http_error(httpx_mock) -> None:
    httpx_mock.add_response(status_code=500)
    with pytest.raises(httpx.HTTPStatusError):
        get_episode(1, 1, 1, "key")


def test_get_episode_empty_name(httpx_mock) -> None:
    httpx_mock.add_response(json={"name": ""})
    title = get_episode(1, 1, 1, "key")
    assert title is None
