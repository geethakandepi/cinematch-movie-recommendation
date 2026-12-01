import { useEffect, useState } from 'react'
import { BrowserRouter, Link, Route, Routes, useNavigate } from 'react-router-dom'
import { Film, Search, Sparkles, Heart, UserRound, Clapperboard, X, LogOut } from 'lucide-react'
import api, { poster } from './services/api'
import MovieCard from './components/MovieCard'
import './App.css'

function AppShell() {
  const [trending, setTrending] = useState([])
  const [popular, setPopular] = useState([])
  const [genres, setGenres] = useState([])
  const [query, setQuery] = useState('')
  const [results, setResults] = useState(null)
  const [selected, setSelected] = useState(null)
  const [details, setDetails] = useState(null)
  const [watchRegion, setWatchRegion] = useState('IN')
  const [watchData, setWatchData] = useState(null)
  const [recommendations, setRecommendations] = useState([])
  const [favorites, setFavorites] = useState([])
  const [active, setActive] = useState('home')
  const [selectedGenres, setSelectedGenres] = useState([])
  const [language, setLanguage] = useState('')
  const [country, setCountry] = useState('')
  const [minRating, setMinRating] = useState('6')
  const [yearFrom, setYearFrom] = useState('')
  const [yearTo, setYearTo] = useState('')
  const [notice, setNotice] = useState('')
  const [auth, setAuth] = useState({ name: '', email: '', password: '' })
  const [authMode, setAuthMode] = useState('login')
  const [showAuth, setShowAuth] = useState(false)
  const [user, setUser] = useState(() => JSON.parse(localStorage.getItem('cinematch_user') || 'null'))
  const navigate = useNavigate()

  useEffect(() => {
    api.get('/movies/trending').then(r => setTrending(r.data)).catch(() => setNotice('Could not load trending movies. Check backend and TMDB settings.'))
    api.get('/movies/popular').then(r => setPopular(r.data)).catch(() => {})
    api.get('/movies/genres').then(r => setGenres(r.data)).catch(() => {})
  }, [])
  const flash = msg => { setNotice(msg); setTimeout(() => setNotice(''), 3500) }
  const search = async e => { e?.preventDefault(); if (!query.trim()) return; try { const r = await api.get('/movies/search', { params: { q: query } }); setResults(r.data); setActive('search') } catch { flash('Search failed. Please try again.') } }
  const openMovie = async movie => { setSelected(movie); setDetails(null); setWatchData(null); try { const r = await api.get(`/movies/${movie.id}`); setDetails(r.data); const w = await api.get(`/movies/${movie.id}/availability/${watchRegion}`); setWatchData(w.data) } catch { flash('Could not load all movie details.') } }
  const changeWatchRegion = async region => { setWatchRegion(region); if (!selected) return; try { const r = await api.get(`/movies/${selected.id}/availability/${region}`); setWatchData(r.data) } catch { setWatchData(null) } }
  const saveFavorite = async movie => { if (!user) { setShowAuth(true); return } try { await api.post('/favorites', { movie_id: movie.id }); flash('Added to your favorites') } catch { flash('Could not save favorite. Please sign in again.') } }
  const loadFavorites = async () => { if (!user) { setShowAuth(true); return } try { const r = await api.get('/favorites'); setFavorites(r.data); setActive('favorites') } catch { flash('Could not load favorites') } }
  const getRecommendations = async e => { e.preventDefault(); const params = { min_rating: minRating, year_from: yearFrom, year_to: yearTo, language, country, genre_ids: selectedGenres.join(',') }; try { const r = await api.get('/recommendations', { params }); setRecommendations(r.data); setActive('recommend') } catch { flash('Recommendation request failed. Check API configuration.') } }
  const submitAuth = async e => { e.preventDefault(); try { const path = authMode === 'register' ? '/auth/register' : '/auth/login'; const r = await api.post(path, auth); localStorage.setItem('cinematch_token', r.data.token); localStorage.setItem('cinematch_user', JSON.stringify(r.data.user)); setUser(r.data.user); setShowAuth(false); flash(`Welcome${r.data.user.name ? `, ${r.data.user.name}` : ''}!`) } catch (err) { flash(err.response?.data?.error || 'Authentication failed') } }
  const logout = () => { localStorage.removeItem('cinematch_token'); localStorage.removeItem('cinematch_user'); setUser(null); flash('You have signed out') }
  const rateMovie = async score => { if (!user || !selected) { setShowAuth(true); return } try { await api.post('/ratings', { movie_id: selected.id, score }); flash('Your rating has been saved') } catch { flash('Could not save rating') } }
  const list = active === 'search' ? results || [] : active === 'recommend' ? recommendations : active === 'favorites' ? favorites : active === 'popular' ? popular : trending
  const title = active === 'search' ? 'Search results' : active === 'recommend' ? 'Made for your taste' : active === 'favorites' ? 'Your watchlist' : active === 'popular' ? 'Popular movies' : 'Trending this week'

  return <div className="app-shell">
    <header className="topbar"><Link to="/" className="brand" onClick={() => setActive('home')}><span className="brand-icon"><Film/></span><span>Cine<span>Match</span></span></Link>
      <nav><button className={active==='home'?'nav-active':''} onClick={() => setActive('home')}>Discover</button><button className={active==='popular'?'nav-active':''} onClick={() => setActive('popular')}>Popular</button><button className={active==='recommend'?'nav-active':''} onClick={() => setActive('recommend')}>AI Picks</button></nav>
      <div className="top-actions"><form className="searchbar" onSubmit={search}><Search size={17}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search movies..."/><button type="submit">Search</button></form><button className="icon-btn" onClick={loadFavorites} title="Favorites"><Heart/></button>{user ? <button className="user-pill" onClick={logout}><LogOut size={15}/>{user.name || 'Sign out'}</button> : <button className="sign-in" onClick={()=>setShowAuth(true)}>Sign in</button>}</div>
    </header>
    <main>
      {active === 'home' && <section className="hero" style={{backgroundImage: trending[0]?.backdrop_path ? `linear-gradient(90deg, #090b14 4%, rgba(9,11,20,.78) 48%, rgba(9,11,20,.15)), url(https://image.tmdb.org/t/p/original${trending[0].backdrop_path})` : undefined}}><div className="hero-copy"><div className="eyebrow"><Sparkles size={15}/> YOUR PERSONAL MOVIE GUIDE</div><h1>Find your next<br/><em>favourite story.</em></h1><p>Discover films that match your mood, taste and curiosity. Let CineMatch do the searching.</p><button className="primary-btn" onClick={()=>setActive('recommend')}>Get recommendations <Sparkles size={16}/></button></div><div className="hero-note"><Clapperboard/> Curated for your taste</div></section>}
      <section className="content-section">
        {active === 'recommend' && <form className="filter-panel" onSubmit={getRecommendations}><div><span className="eyebrow"><Sparkles size={14}/> PERSONALIZED DISCOVERY</span><h2>What are you in the mood for?</h2><p>Choose your preferences. CineMatch will rank matching movies using content similarity.</p></div>
          <label>Genres <div className="genre-options">{genres.map(g=><button type="button" key={g.id} className={selectedGenres.includes(g.id)?'chip selected':'chip'} onClick={()=>setSelectedGenres(old=>old.includes(g.id)?old.filter(x=>x!==g.id):[...old,g.id])}>{g.name}</button>)}</div></label>
          <div className="filter-grid"><label>Original language <select value={language} onChange={e=>setLanguage(e.target.value)}><option value="">Any language</option><option value="en">English</option><option value="hi">Hindi</option><option value="te">Telugu</option><option value="ta">Tamil</option><option value="ml">Malayalam</option><option value="ko">Korean</option><option value="ja">Japanese</option><option value="es">Spanish</option></select></label>
          <label>Production country <select value={country} onChange={e=>setCountry(e.target.value)}><option value="">Any country</option><option value="IN">India</option><option value="US">United States</option><option value="KR">South Korea</option><option value="JP">Japan</option><option value="GB">United Kingdom</option></select></label>
          <label>Minimum rating <select value={minRating} onChange={e=>setMinRating(e.target.value)}>{[0,5,6,7,8,9].map(n=><option key={n} value={n}>{n}+</option>)}</select></label><label>From year <input type="number" min="1900" max="2030" placeholder="e.g. 2015" value={yearFrom} onChange={e=>setYearFrom(e.target.value)}/></label><label>To year <input type="number" min="1900" max="2030" placeholder="e.g. 2026" value={yearTo} onChange={e=>setYearTo(e.target.value)}/></label></div>
          <button className="primary-btn" type="submit">Generate AI recommendations <Sparkles size={16}/></button>
        </form>}
        <div className="section-heading"><div><span className="eyebrow">{active==='home'?'HANDPICKED FOR MOVIE LOVERS':'CINEMATCH DISCOVERY'}</span><h2>{title}</h2></div>{active==='home' && <button className="text-btn" onClick={()=>setActive('popular')}>Explore popular <span>→</span></button>}</div>
        {list.length ? <div className="movie-grid">{list.map(m=><MovieCard key={m.id || m.movie_id} movie={{...m, id:m.id || m.movie_id, title:m.title}} onSelect={openMovie} onFavorite={saveFavorite}/>)}</div> : <div className="empty-state">{active==='recommend'?'Choose your preferences above and generate recommendations.':'No movies to display yet. Check your API connection.'}</div>}
      </section>
    </main>
    <footer><div className="brand"><span className="brand-icon"><Film/></span><span>Cine<span>Match</span></span></div><p>Movie discovery, made personal.</p><small>Movie data and images provided by TMDB. This product uses the TMDB API but is not endorsed or certified by TMDB.</small></footer>
    {notice && <div className="toast">{notice}</div>}
    {selected && <div className="modal-backdrop" onClick={()=>setSelected(null)}><div className="details-modal" onClick={e=>e.stopPropagation()}><button className="close-btn" onClick={()=>setSelected(null)}><X/></button><div className="detail-layout"><img src={poster(selected.poster_path)} alt="Movie poster"/><div><span className="eyebrow">MOVIE DETAILS</span><h2>{details?.movie?.title || selected.title}</h2><p className="detail-rating">★ {Number(selected.vote_average || 0).toFixed(1)} / 10 · {(selected.release_date||'').slice(0,4)}</p><p>{details?.movie?.overview || selected.overview || 'No description available.'}</p><p><b>Original language:</b> {(details?.movie?.original_language || selected.original_language || 'N/A').toUpperCase()}</p><p><b>Production countries:</b> {details?.movie?.production_countries?.map(c=>c.name).join(', ') || 'Not listed'}</p><label className="watch-region">Check streaming availability in <select value={watchRegion} onChange={e=>changeWatchRegion(e.target.value)}><option value="IN">India</option><option value="US">United States</option><option value="GB">United Kingdom</option><option value="KR">South Korea</option><option value="JP">Japan</option></select></label><p><b>Streaming providers:</b> {[...(watchData?.flatrate||[]),...(watchData?.rent||[]),...(watchData?.buy||[])].map(p=>p.provider_name).filter((v,i,a)=>a.indexOf(v)===i).join(', ') || 'No provider listing returned for this country'}</p><div className="rating-actions"><span>Rate this movie:</span>{[2,4,6,8,10].map(n=><button key={n} onClick={()=>rateMovie(n)}>{n}</button>)}</div><button className="primary-btn" onClick={()=>saveFavorite(selected)}><Heart size={16}/> Add to favorites</button></div></div></div></div>}
    {showAuth && <div className="modal-backdrop" onClick={()=>setShowAuth(false)}><form className="auth-modal" onSubmit={submitAuth} onClick={e=>e.stopPropagation()}><button type="button" className="close-btn" onClick={()=>setShowAuth(false)}><X/></button><span className="eyebrow">WELCOME TO CINEMATCH</span><h2>{authMode==='login'?'Sign in':'Create your account'}</h2>{authMode==='register'&&<label>Your name<input required value={auth.name} onChange={e=>setAuth({...auth,name:e.target.value})}/></label>}<label>Email<input type="email" required value={auth.email} onChange={e=>setAuth({...auth,email:e.target.value})}/></label><label>Password<input type="password" minLength="8" required value={auth.password} onChange={e=>setAuth({...auth,password:e.target.value})}/></label><button className="primary-btn" type="submit">{authMode==='login'?'Sign in':'Create account'}</button><button type="button" className="text-btn" onClick={()=>setAuthMode(authMode==='login'?'register':'login')}>{authMode==='login'?"Don't have an account? Register":"Already registered? Sign in"}</button></form></div>}
  </div>
}
export default function App(){return <BrowserRouter><AppShell/></BrowserRouter>}
