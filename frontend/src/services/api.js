import axios from 'axios'
const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || 'http://localhost:5000/api' })
api.interceptors.request.use(config => {
  const token = localStorage.getItem('cinematch_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})
export const poster = path => path ? `https://image.tmdb.org/t/p/w500${path}` : 'https://placehold.co/500x750/171a2b/ffffff?text=No+Poster'
export default api
