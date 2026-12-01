from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def recommend_by_content(movies, preferred_genres=None, preferred_language=None,
                         min_rating=0, year_from=None, year_to=None, limit=20):
    """Content-based ranking using movie overview + genre metadata and user filters."""
    preferred_genres = set(preferred_genres or [])
    filtered = []
    for movie in movies:
        rating = float(movie.get("vote_average") or 0)
        year_text = movie.get("release_year") or ""
        try:
            year = int(year_text)
        except (TypeError, ValueError):
            year = None
        if rating < float(min_rating or 0):
            continue
        if preferred_language and movie.get("original_language") != preferred_language:
            continue
        if year_from and (year is None or year < int(year_from)):
            continue
        if year_to and (year is None or year > int(year_to)):
            continue
        filtered.append(movie)

    if not filtered:
        return []

    documents = []
    for m in filtered:
        genre_names = " ".join(str(x) for x in m.get("genre_names", []))
        documents.append(f"{m.get('title', '')} {m.get('overview', '')} {genre_names}")

    # The preference profile is included as a query document for semantic matching.
    preference_text = " ".join(sorted(preferred_genres))
    if preferred_language:
        preference_text += f" language {preferred_language}"
    corpus = documents + [preference_text or "popular well rated movie"]
    matrix = TfidfVectorizer(stop_words="english", max_features=5000).fit_transform(corpus)
    similarities = cosine_similarity(matrix[-1], matrix[:-1]).flatten()

    ranked = []
    for movie, similarity in zip(filtered, similarities):
        genre_match = len(preferred_genres.intersection(set(movie.get("genre_names", []))))
        rating_score = min(float(movie.get("vote_average") or 0) / 10, 1)
        popularity_score = min(float(movie.get("popularity") or 0) / 100, 1)
        # Transparent weighted score: text similarity 60%, genre match 25%, rating 10%, popularity 5%.
        genre_score = genre_match / max(len(preferred_genres), 1) if preferred_genres else 0.5
        score = 0.60 * float(similarity) + 0.25 * genre_score + 0.10 * rating_score + 0.05 * popularity_score
        item = dict(movie)
        item["match_score"] = round(score * 100, 1)
        item["recommendation_reason"] = "Matched your selected genres and movie content" if preferred_genres else "Ranked by content similarity and rating"
        ranked.append(item)
    return sorted(ranked, key=lambda x: x["match_score"], reverse=True)[:limit]
