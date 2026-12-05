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
    <div className="absolute inset-x-0 top-0 h-[380px] md:h-[440px] z-0 overflow-hidden pointer-events-none select-none">
      {backdrop && (
        <img src={backdrop} alt="" className="absolute inset-0 w-full h-full object-cover object-center" />
      )}
      <div className="absolute inset-0 bg-[#0b0d17]/55" />
      <div
        className="absolute inset-0"
        style={{ background: 'linear-gradient(to bottom, transparent 35%, var(--bg-primary) 100%)' }}
      />
      <button
        type="button"
        onClick={goDetail}
        className="pointer-events-auto absolute top-4 left-4 md:top-6 md:left-6 max-w-[80%] flex items-center gap-2 px-3 py-1.5 rounded-lg bg-black/40 backdrop-blur-sm border border-white/10 hover:bg-black/60 text-xs text-gray-200 transition-all cursor-pointer"
      >
        <span className="text-indigo-300 font-bold uppercase tracking-wider whitespace-nowrap">
          Trending {mediaType === 'tv' ? 'show' : 'movie'}
        </span>
        <span className="truncate font-semibold">{title}</span>
        {typeof rating === 'number' && rating > 0 && (
          <span className="text-yellow-300 font-bold whitespace-nowrap">⭐ {rating.toFixed(1)}</span>
        )}
      </button>
    </div>
  )
}
