import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { addFavorite, removeFavorite } from '../api/endpoints'
import { useAuth } from '../hooks/useAuth'

export default function MovieCard({ item, onFavChange, mediaType: forceMediaType }) {
  const navigate = useNavigate()
  const { user } = useAuth()
  const [isFav, setIsFav] = useState(false)
  const [imgFailed, setImgFailed] = useState(false)

  const id = item.Id || item.id
  const title = item.Title || item.title || item.name || 'Untitled'
  const poster = item.Poster_path || item.poster_path || ''
  const posterUrl = poster && !imgFailed ? (poster.startsWith('http') ? poster : `https://image.tmdb.org/t/p/w400${poster}`) : ''
  const date = item.Release_date || item['Starting Date'] || item.release_date || ''
  const year = date.split('-')[0]
  // Real rating out of 10. Popularity scores (e.g. 350) are not ratings, so they are skipped.
  const rawRating = item.Rating ?? item.vote_average ?? (item.Popularity <= 10 ? item.Popularity : null)
  const displayRating = typeof rawRating === 'number' && rawRating > 0 ? rawRating.toFixed(1) : ''
  const mediaType = forceMediaType || item.media_type || 'movie'

  useEffect(() => { setIsFav(item._isFav || false) }, [item._isFav])

  const handleFav = async (e) => {
    e.stopPropagation()
    if (!user) return
    try {
      if (isFav) { await removeFavorite(title); setIsFav(false) }
      else { await addFavorite(title); setIsFav(true) }
      onFavChange?.()
    } catch {}
  }

  const handleWatch = (e) => {
    e.stopPropagation()
    navigate(`/watch/${mediaType}/${id}`)
  }

  return (
    <div
      onClick={() => navigate(`/${mediaType === 'tv' ? 'tv' : 'movie'}/${id}`)}
      className="group msp-fade-up cursor-pointer"
    >
      <div className="relative aspect-[2/3] rounded-2xl overflow-hidden bg-[var(--bg-card)] ring-1 ring-white/5 shadow-lg shadow-black/30 transition-all duration-500 ease-out group-hover:-translate-y-1.5 group-hover:shadow-2xl group-hover:shadow-indigo-500/25 group-hover:ring-indigo-400/40">
        {posterUrl ? (
          <img
            src={posterUrl}
            alt={title}
            loading="lazy"
            onError={() => setImgFailed(true)}
            className="w-full h-full object-cover transition-transform duration-700 ease-out group-hover:scale-110"
          />
        ) : (
          <div className="w-full h-full flex flex-col items-center justify-center gap-2 bg-gradient-to-br from-indigo-900/40 to-purple-900/40">
            <svg className="w-10 h-10 text-[var(--text-muted)]" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 10.5l4.72-4.72a.75.75 0 011.28.53v11.38a.75.75 0 01-1.28.53l-4.72-4.72M4.5 18.75h9a2.25 2.25 0 002.25-2.25v-9a2.25 2.25 0 00-2.25-2.25h-9A2.25 2.25 0 002.25 7.5v9a2.25 2.25 0 002.25 2.25z" />
            </svg>
            <span className="text-[10px] text-[var(--text-muted)] px-3 text-center line-clamp-2">{title}</span>
          </div>
        )}

        {/* Dark gradient reveals on hover */}
        <div className="absolute inset-0 bg-gradient-to-t from-black/95 via-black/40 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />

        {/* Rating: shown on hover */}
        {displayRating && (
          <div className="absolute top-2.5 left-2.5 px-2 py-1 rounded-full text-[11px] font-bold text-white bg-black/60 backdrop-blur-md border border-yellow-400/30 opacity-0 -translate-y-1 group-hover:opacity-100 group-hover:translate-y-0 transition-all duration-300">
            <span className="text-yellow-400">★</span> {displayRating}<span className="text-gray-400 font-medium">/10</span>
          </div>
        )}

        {/* Actions: shown on hover */}
        <div className="absolute inset-x-0 bottom-0 p-3 flex items-center gap-2 translate-y-3 opacity-0 group-hover:translate-y-0 group-hover:opacity-100 transition-all duration-300">
          <button
            onClick={handleWatch}
            className="flex-1 flex items-center justify-center gap-1.5 h-9 rounded-xl bg-gradient-to-r from-indigo-500 to-purple-500 hover:from-indigo-400 hover:to-purple-400 text-white text-xs font-bold shadow-lg shadow-indigo-500/30 cursor-pointer transition-all"
          >
            <svg className="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 24 24"><path d="M8 5v14l11-7z" /></svg>
            Play
          </button>
          <button
            onClick={handleFav}
            aria-label={isFav ? 'Remove from favorites' : 'Add to favorites'}
            className={`w-9 h-9 flex-shrink-0 rounded-xl flex items-center justify-center backdrop-blur-md border cursor-pointer transition-all hover:scale-105 ${
              isFav ? 'bg-red-500/30 border-red-400/40 text-red-400' : 'bg-white/10 border-white/10 text-white hover:bg-white/20'
            }`}
          >
            <svg className="w-4 h-4" fill={isFav ? 'currentColor' : 'none'} stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" />
            </svg>
          </button>
        </div>

        {item._progress > 0 && (
          <div className="absolute bottom-0 left-0 right-0 h-1 bg-gray-800/60">
            <div className="h-full bg-gradient-to-r from-indigo-500 to-purple-500" style={{ width: `${Math.min(item._progress * 100, 100)}%` }} />
          </div>
        )}
      </div>

      <div className="mt-2.5 px-1">
        <h3 className="text-sm font-semibold text-[var(--text-primary)] truncate leading-snug group-hover:text-indigo-300 transition-colors">{title}</h3>
        {year && <p className="text-xs text-[var(--text-muted)] mt-0.5">{year}</p>}
      </div>
    </div>
  )
}
