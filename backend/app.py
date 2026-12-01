import os
from werkzeug.exceptions import HTTPException
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, request, g
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

from database import query
from tmdb import tmdb_get, normalize_movie
from recommender import recommend_by_content

load_dotenv()
app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": os.getenv("FRONTEND_URL", "http://localhost:5173")}})
JWT_SECRET = os.getenv("JWT_SECRET", "development-only-change-this-secret")
IMAGE_BASE = "https://image.tmdb.org/t/p/w500"


def error(message, status=400):
    return jsonify({"error": message}), status


def token_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        token = header.replace("Bearer ", "", 1) if header.startswith("Bearer ") else ""
        if not token:
            return error("Authentication required", 401)
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
            g.user_id = int(payload["user_id"])
        except Exception:
            return error("Invalid or expired token", 401)
        return fn(*args, **kwargs)
    return wrapper


def cache_movie(movie):
    movie_id = movie.get("id")
    if not movie_id:
        return
    release = movie.get("release_date") or ""
    year = int(release[:4]) if len(release) >= 4 and release[:4].isdigit() else None
    genre_ids = movie.get("genre_ids") or [g.get("id") for g in movie.get("genres", [])]
    genre_names = movie.get("genre_names") or [g.get("name") for g in movie.get("genres", [])]
    query("""INSERT INTO movies(movie_id,title,genre,language,region,release_year,rating,description,poster_path)
              VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)
              ON CONFLICT(movie_id) DO UPDATE SET title=EXCLUDED.title, genre=EXCLUDED.genre,
              language=EXCLUDED.language, region=EXCLUDED.region, release_year=EXCLUDED.release_year,
              rating=EXCLUDED.rating, description=EXCLUDED.description, poster_path=EXCLUDED.poster_path""",
          (movie_id, movie.get("title") or movie.get("original_title"), ", ".join(genre_names or []),
           movie.get("original_language"), ", ".join(movie.get("origin_country") or [c.get("iso_3166_1") for c in movie.get("production_countries", [])]), year,
           movie.get("vote_average"), movie.get("overview"), movie.get("poster_path")), "none")
    for gid, gname in zip(genre_ids or [], genre_names or []):
        query("INSERT INTO genres(genre_id,name) VALUES(%s,%s) ON CONFLICT(genre_id) DO UPDATE SET name=EXCLUDED.name", (gid, gname), "none")
        query("INSERT INTO movie_genres(movie_id,genre_id) VALUES(%s,%s) ON CONFLICT DO NOTHING", (movie_id, gid), "none")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "application": "CineMatch API"})

@app.route("/")
def home():
    return jsonify({
        "status": "ok",
        "application": "CineMatch API",
        "message": "Backend is running successfully"
    })


@app.post("/api/auth/register")
def register():
    data = request.get_json(silent=True) or {}
    name, email, password = data.get("name", "").strip(), data.get("email", "").strip().lower(), data.get("password", "")
    if not name or not email or len(password) < 8:
        return error("Name, valid email and password (at least 8 characters) are required")
    try:
        user = query("INSERT INTO users(name,email,password) VALUES(%s,%s,%s) RETURNING user_id,name,email",
                     (name, email, generate_password_hash(password)), "one")
    except Exception as exc:
        if "users_email_key" in str(exc):
            return error("An account with this email already exists", 409)
        raise
    token = jwt.encode({"user_id": user["user_id"], "exp": datetime.now(timezone.utc) + timedelta(days=7)}, JWT_SECRET, algorithm="HS256")
    return jsonify({"token": token, "user": user}), 201


@app.post("/api/auth/login")
def login():
    data = request.get_json(silent=True) or {}
    user = query("SELECT user_id,name,email,password FROM users WHERE email=%s", ((data.get("email") or "").lower(),), "one")
    if not user or not check_password_hash(user["password"], data.get("password", "")):
        return error("Incorrect email or password", 401)
    token = jwt.encode({"user_id": user["user_id"], "exp": datetime.now(timezone.utc) + timedelta(days=7)}, JWT_SECRET, algorithm="HS256")
    return jsonify({"token": token, "user": {"user_id": user["user_id"], "name": user["name"], "email": user["email"]}})


@app.get("/api/movies/trending")
def trending():
    data = tmdb_get("/trending/movie/week", {"language": "en-US"})
    return jsonify([normalize_movie(m) for m in data.get("results", [])])


@app.get("/api/movies/popular")
def popular():
    data = tmdb_get("/movie/popular", {"language": "en-US", "page": request.args.get("page", 1)})
    return jsonify([normalize_movie(m) for m in data.get("results", [])])


@app.get("/api/movies/search")
def search_movies():
    q = request.args.get("q", "").strip()
    if not q:
        return error("Search query q is required")
    data = tmdb_get("/search/movie", {"query": q, "include_adult": "false", "language": "en-US"})
    return jsonify([normalize_movie(m) for m in data.get("results", [])])


@app.get("/api/movies/genres")
def genres():
    data = tmdb_get("/genre/movie/list", {"language": "en"})
    return jsonify(data.get("genres", []))


@app.get("/api/movies/<int:movie_id>")
def movie_details(movie_id):
    movie = tmdb_get(f"/movie/{movie_id}", {"append_to_response": "credits,similar"})
    cache_movie(movie)
    providers = tmdb_get(f"/movie/{movie_id}/watch/providers").get("results", {})
    return jsonify({"movie": movie, "providers": providers})


@app.get("/api/movies/<int:movie_id>/similar")
def similar_movies(movie_id):
    data = tmdb_get(f"/movie/{movie_id}/similar", {"language": "en-US"})
    return jsonify([normalize_movie(m) for m in data.get("results", [])])


@app.get("/api/recommendations")
def recommendations():
    params = {"language": "en-US", "sort_by": "popularity.desc", "include_adult": "false", "page": 1}
    genre_ids = request.args.get("genre_ids", "").strip()
    language = request.args.get("language", "").strip()
    country = request.args.get("country", "").strip().upper()
    year_from, year_to = request.args.get("year_from"), request.args.get("year_to")
    if genre_ids: params["with_genres"] = genre_ids
    if language: params["with_original_language"] = language
    if country: params["with_origin_country"] = country
    if year_from: params["primary_release_date.gte"] = f"{year_from}-01-01"
    if year_to: params["primary_release_date.lte"] = f"{year_to}-12-31"
    data = tmdb_get("/discover/movie", params)
    genre_list = tmdb_get("/genre/movie/list", {"language": "en"}).get("genres", [])
    genre_map = {g["id"]: g["name"] for g in genre_list}
    movies = []
    for raw in data.get("results", []):
        m = normalize_movie(raw)
        m["genre_names"] = [genre_map.get(i, "") for i in m.get("genre_ids", [])]
        movies.append(m)
    ranked = recommend_by_content(movies, preferred_genres=[genre_map.get(int(x), "") for x in genre_ids.split(",") if x.isdigit()],
                                   preferred_language=language or None, min_rating=request.args.get("min_rating", 0),
                                   year_from=year_from, year_to=year_to)
    return jsonify(ranked)


@app.get("/api/movies/<int:movie_id>/availability/<region>")
def availability(movie_id, region):
    data = tmdb_get(f"/movie/{movie_id}/watch/providers").get("results", {})
    return jsonify(data.get(region.upper(), {}))


@app.post("/api/preferences")
@token_required
def save_preferences():
    data = request.get_json(silent=True) or {}
    query("UPDATE users SET region=%s, language=%s WHERE user_id=%s",
          (data.get("region"), data.get("language"), g.user_id), "none")
    return jsonify({"message": "Preferences saved"})


@app.get("/api/favorites")
@token_required
def get_favorites():
    rows = query("SELECT m.* FROM favorites f JOIN movies m ON m.movie_id=f.movie_id WHERE f.user_id=%s ORDER BY f.created_at DESC", (g.user_id,))
    return jsonify(rows)


@app.post("/api/favorites")
@token_required
def add_favorite():
    data = request.get_json(silent=True) or {}
    movie_id = data.get("movie_id")
    if not movie_id: return error("movie_id is required")
    movie = tmdb_get(f"/movie/{int(movie_id)}")
    cache_movie(movie)
    query("INSERT INTO favorites(user_id,movie_id) VALUES(%s,%s) ON CONFLICT(user_id,movie_id) DO NOTHING", (g.user_id, movie_id), "none")
    return jsonify({"message": "Added to favorites"}), 201


@app.delete("/api/favorites/<int:movie_id>")
@token_required
def remove_favorite(movie_id):
    query("DELETE FROM favorites WHERE user_id=%s AND movie_id=%s", (g.user_id, movie_id), "none")
    return jsonify({"message": "Removed from favorites"})


@app.post("/api/ratings")
@token_required
def save_rating():
    data = request.get_json(silent=True) or {}
    movie_id, score = data.get("movie_id"), data.get("score")
    if not movie_id or score is None or not 0 <= float(score) <= 10:
        return error("movie_id and score between 0 and 10 are required")
    movie = tmdb_get(f"/movie/{int(movie_id)}")
    cache_movie(movie)
    row = query("""INSERT INTO ratings(user_id,movie_id,score,review_text) VALUES(%s,%s,%s,%s)
                   ON CONFLICT(user_id,movie_id) DO UPDATE SET score=EXCLUDED.score,review_text=EXCLUDED.review_text,created_at=NOW()
                   RETURNING rating_id,user_id,movie_id,score,review_text,created_at""",
                (g.user_id, movie_id, score, data.get("review_text", "")), "one")
    return jsonify(row), 201


@app.errorhandler(requests.RequestException)
def tmdb_error(exc):
    return jsonify({"error": "Movie data service is temporarily unavailable", "detail": str(exc)}), 502


@app.errorhandler(HTTPException)
def handle_http_exception(exc):
    return jsonify({"error": exc.description}), exc.code


@app.errorhandler(Exception)
def unexpected_error(exc):
    app.logger.exception("Unhandled application error")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=True)
