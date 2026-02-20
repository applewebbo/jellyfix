"""TMDb API client for movie metadata lookup."""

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
