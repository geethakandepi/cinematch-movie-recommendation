# CineMatch — Movie Recommendation System

A 24-hour MVP starter based on the supplied Movie Recommendation System abstract.

## Stack
- React + Vite frontend
- Python + Flask REST API
- Supabase PostgreSQL database
- TMDB API for movie metadata
- Scikit-learn TF-IDF + cosine similarity for content-based ranking

## 1. Database
Run `backend/schema.sql` in Supabase SQL Editor.

## 2. Backend
Use Python 3.11 or newer (3.12+ is supported by current Supabase Python tooling, but this starter uses psycopg2 directly).

```powershell
cd backend
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set:
- `TMDB_ACCESS_TOKEN`: TMDB API Read Access Token
- `DATABASE_URL`: Supabase PostgreSQL connection URI (include `sslmode=require`)
- `JWT_SECRET`: a long random secret
- `FRONTEND_URL=http://localhost:5173`

Start backend:
```powershell
python app.py
```
Health check: `http://localhost:5000/api/health`

## 3. Frontend
In a second terminal:
```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```
Open the local URL printed by Vite, normally `http://localhost:5173`.

## 4. API routes
- `GET /api/health`
- `POST /api/auth/register`, `POST /api/auth/login`
- `GET /api/movies/trending`, `/popular`, `/search?q=...`, `/genres`
- `GET /api/movies/:id`
- `GET /api/movies/:id/similar`
- `GET /api/movies/:id/availability/:region`
- `GET /api/recommendations?genre_ids=...&language=te&country=IN&min_rating=7&year_from=2015`
- Authenticated: `GET/POST /api/favorites`, `DELETE /api/favorites/:movie_id`, `POST /api/ratings`, `POST /api/preferences`

## Notes and limitations
- Recommendation ranking uses TF-IDF text similarity, genre match, TMDB rating and popularity. This is content-based recommendation, not collaborative filtering.
- The production-country filter is supported by TMDB Discover. Streaming availability is exposed by the backend route `/api/movies/:id/availability/:region`; connect it to the movie details UI if that filter must be visible in the first submission.
- Actor and movie-actor tables are created to preserve the abstract's data model. Actor records are not yet populated by this MVP.
- This is a student MVP, not a security-audited production service. Before real public use, tighten database permissions, rate limits, token handling, validation, and account security.
- TMDB attribution is shown in the footer. Review TMDB's current terms and attribution requirements before deployment.
