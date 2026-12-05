import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { fetchTrending } from '../api/endpoints'

export default function HeroBackground({ type = 'movie' }) {
  const navigate = useNavigate()
  const [item, setItem] = useState(null)
  const mediaType = type === 'tv' ? 'tv' : 'movie'

  useEffect(() => {
    let cancelled = false
    setItem(null)
    fetchTrending('week')
      .then(list => {
        if (!cancelled) setItem(list.find(i => i.media_type === mediaType) || null)
      })
      .catch(() => {})
    return () => { cancelled = true }
  }, [mediaType])

  if (!item) return null

  const id = item.Id || item.id
  const title = item.Title || item.title || item.name || ''
  const backdrop = item.Backdrop_path || ''
  const rating = item.Rating
  const goDetail = () => navigate(`/${mediaType}/${id}`)

  return (
    <div className="absolute inset-x-0 top-0 h-[460px] md:h-[540px] z-0 overflow-hidden pointer-events-none select-none bg-[#0b0d17]">
      {backdrop && (
        <img
          src={backdrop}
          alt=""
          className="absolute inset-0 w-full h-full object-cover object-[center_25%]"
        />
      )}
      {/* Light tint only, so the image keeps its natural colours */}
      <div className="absolute inset-0 bg-gradient-to-r from-[#0b0d17]/75 via-[#0b0d17]/10 to-[#0b0d17]/40" />
      <div className="absolute inset-0 bg-gradient-to-t from-black/20 via-transparent to-transparent" />
      {/* Smooth fade into the page background */}
      <div
        className="absolute inset-0"
        style={{ background: 'linear-gradient(to bottom, transparent 55%, var(--bg-primary) 100%)' }}
      />
      <button
        type="button"
        onClick={goDetail}
        className="pointer-events-auto absolute top-4 left-4 md:top-6 md:left-6 max-w-[80%] flex items-center gap-2 px-3.5 py-2 rounded-full msp-glass border border-white/10 hover:border-indigo-400/40 text-xs text-gray-200 transition-all cursor-pointer"
      >
        <span className="w-1.5 h-1.5 rounded-full bg-indigo-400 animate-pulse" />
        <span className="text-indigo-300 font-bold uppercase tracking-wider whitespace-nowrap">
          Trending {mediaType === 'tv' ? 'show' : 'movie'}
        </span>
        <span className="truncate font-semibold">{title}</span>
        {typeof rating === 'number' && rating > 0 && (
          <span className="text-yellow-300 font-bold whitespace-nowrap">★ {rating.toFixed(1)}</span>
        )}
      </button>
    </div>
  )
}
