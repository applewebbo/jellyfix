"""TMDb API client for movie and TV metadata lookup."""

import httpx

_BASE_URL = "https://api.themoviedb.org/3"


def search_movie(
    query: str,
    api_key: str,
    year: int | None = None,
    language: str = "it-IT",
) -> list[dict]:
    """Search TMDb for a movie. Returns results with title, year and id."""
    params: dict[str, str | int] = {
        "api_key": api_key,
        "query": query,
        "language": language,
    }
    if year:
        params["year"] = year

    response = httpx.get(f"{_BASE_URL}/search/movie", params=params, timeout=10)
    response.raise_for_status()

    return [
        {
            "title": r["title"],
            "year": r["release_date"][:4] if r.get("release_date") else "",
            "id": r["id"],
        }
        for r in response.json().get("results", [])
    ]


def search_tv(
    query: str,
    api_key: str,
    language: str = "it-IT",
) -> list[dict]:
    """Search TMDb for a TV show. Returns results with name and id."""
    params: dict[str, str] = {
        "api_key": api_key,
        "query": query,
        "language": language,
    }

    response = httpx.get(f"{_BASE_URL}/search/tv", params=params, timeout=10)
    response.raise_for_status()

    return [
        {
            "name": r["name"],
            "id": r["id"],
        }
        for r in response.json().get("results", [])
    ]


def get_episode(
    show_id: int,
    season: int,
    episode: int,
    api_key: str,
    language: str = "it-IT",
) -> str | None:
    """Fetch episode title from TMDb. Returns None if not found."""
    params: dict[str, str] = {
        "api_key": api_key,
        "language": language,
    }

    response = httpx.get(
        f"{_BASE_URL}/tv/{show_id}/season/{season}/episode/{episode}",
        params=params,
        timeout=10,
    )
    if response.status_code == 404:
        return None
    response.raise_for_status()

    return response.json().get("name") or None
