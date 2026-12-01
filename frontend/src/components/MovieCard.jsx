import { Heart, Star } from 'lucide-react'
import { poster } from '../services/api'
export default function MovieCard({ movie, onSelect, onFavorite }) {
  return <article className="movie-card">
    <button className="poster-button" onClick={() => onSelect(movie)} aria-label={`View ${movie.title}`}>
      <img src={poster(movie.poster_path)} alt={`${movie.title} poster`} loading="lazy" />
      <span className="rating"><Star size={13} fill="currentColor"/> {Number(movie.vote_average || movie.rating || 0).toFixed(1)}</span>
    </button>
    <div className="movie-meta"><button className="movie-title" onClick={() => onSelect(movie)}>{movie.title}</button>
      <span>{(movie.release_date || `${movie.release_year || ''}`).slice(0,4) || 'Year unavailable'}</span></div>
    {onFavorite && <button className="favorite-btn" onClick={() => onFavorite(movie)} title="Add to favorites"><Heart size={17}/></button>}
  </article>
}
