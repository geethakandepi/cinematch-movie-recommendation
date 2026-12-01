-- Run this entire file in Supabase SQL Editor.
CREATE TABLE IF NOT EXISTS users (
  user_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name VARCHAR(100), email VARCHAR(255) UNIQUE NOT NULL,
  password VARCHAR(255), region VARCHAR(100), language VARCHAR(50),
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS movies (
  movie_id BIGINT PRIMARY KEY, title VARCHAR(255) NOT NULL, genre TEXT,
  language VARCHAR(20), region VARCHAR(100), release_year INTEGER,
  rating DECIMAL(3,1), description TEXT, poster_path TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS genres (
  genre_id INTEGER PRIMARY KEY, name VARCHAR(100) UNIQUE NOT NULL
);
CREATE TABLE IF NOT EXISTS movie_genres (
  movie_id BIGINT REFERENCES movies(movie_id) ON DELETE CASCADE,
  genre_id INTEGER REFERENCES genres(genre_id) ON DELETE CASCADE,
  PRIMARY KEY(movie_id, genre_id)
);
CREATE TABLE IF NOT EXISTS actors (
  actor_id BIGINT PRIMARY KEY, name VARCHAR(255) NOT NULL,
  dob DATE, nationality VARCHAR(100)
);
CREATE TABLE IF NOT EXISTS movie_actors (
  movie_id BIGINT REFERENCES movies(movie_id) ON DELETE CASCADE,
  actor_id BIGINT REFERENCES actors(actor_id) ON DELETE CASCADE,
  PRIMARY KEY(movie_id, actor_id)
);
CREATE TABLE IF NOT EXISTS ratings (
  rating_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id BIGINT REFERENCES users(user_id) ON DELETE CASCADE,
  movie_id BIGINT REFERENCES movies(movie_id) ON DELETE CASCADE,
  score DECIMAL(3,1) CHECK(score >= 0 AND score <= 10),
  review_text TEXT, created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(user_id, movie_id)
);
CREATE TABLE IF NOT EXISTS favorites (
  fav_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id BIGINT REFERENCES users(user_id) ON DELETE CASCADE,
  movie_id BIGINT REFERENCES movies(movie_id) ON DELETE CASCADE,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(user_id, movie_id)
);
CREATE INDEX IF NOT EXISTS idx_movies_title ON movies(title);
CREATE INDEX IF NOT EXISTS idx_movies_year ON movies(release_year);
CREATE INDEX IF NOT EXISTS idx_ratings_user ON ratings(user_id);
CREATE INDEX IF NOT EXISTS idx_favorites_user ON favorites(user_id);
