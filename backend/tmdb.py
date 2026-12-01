import os
import requests

BASE = "https://api.themoviedb.org/3"


def tmdb_get(path, params=None):
    token = os.getenv("TMDB_ACCESS_TOKEN")
    if not token:
        raise RuntimeError("TMDB_ACCESS_TOKEN is not configured")
    headers = {"Authorization": f"Bearer {token}", "accept": "application/json"}
    response = requests.get(f"{BASE}{path}", headers=headers, params=params or {}, timeout=20)
    response.raise_for_status()
    return response.json()


def normalize_movie(movie):
    return {
        "id": movie.get("id"),
        "title": movie.get("title") or movie.get("original_title"),
        "overview": movie.get("overview", ""),
        "release_date": movie.get("release_date", ""),
        "release_year": (movie.get("release_date") or "")[:4],
        "vote_average": movie.get("vote_average", 0),
        "vote_count": movie.get("vote_count", 0),
        "poster_path": movie.get("poster_path"),
        "backdrop_path": movie.get("backdrop_path"),
        "genre_ids": movie.get("genre_ids", []),
        "original_language": movie.get("original_language", ""),
        "original_title": movie.get("original_title", ""),
        "origin_country": movie.get("origin_country", []),
        "popularity": movie.get("popularity", 0),
    }
