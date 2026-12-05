import { useNavigate } from 'react-router-dom'

export default function TrendingHero({ item, type = 'movie' }) {
  const navigate = useNavigate()
  if (!item) return null

  const id = item.Id || item.id
  const title = item.Title || item.title || item.name || ''
  const backdrop = item.Backdrop_path || ''
  const overview = item.Overview || ''
  const rating = item.Rating
  const genres = (item.Genre || '').split('|').filter(Boolean).slice(0, 3)
  const goDetail = () => navigate(`/${type === 'tv' ? 'tv' : 'movie'}/${id}`)

  return (
    <div
      onClick={goDetail}
      className="relative w-full h-[420px] md:h-[480px] rounded-2xl overflow-hidden cursor-pointer border border-[var(--border-primary)]"
      style={backdrop ? { backgroundImage: `url(${backdrop})`, backgroundSize: 'cover', backgroundPosition: 'center' } : {}}
    >
      {!backdrop && <div className="absolute inset-0 bg-gradient-to-br from-indigo-900/40 to-purple-900/40" />}
      <div className="absolute inset-0 bg-gradient-to-r from-[#0b0d17] via-[#0b0d17]/70 to-transparent" />
      <div className="absolute inset-0 bg-gradient-to-t from-[#0b0d17] via-transparent to-transparent" />
      <div className="relative z-10 h-full flex flex-col justify-end p-6 md:p-10 max-w-2xl">
        <span className="text-xs font-bold tracking-widest text-indigo-300 uppercase mb-2">
          Trending {type === 'tv' ? 'TV show' : 'movie'} this week
        </span>
        <div className="flex flex-wrap items-center gap-2 mb-3">
          {genres.map(g => (
            <span key={g} className="px-3 py-1 bg-indigo-500/15 text-indigo-300 text-xs font-semibold rounded-md">{g}</span>
          ))}
          {typeof rating === 'number' && rating > 0 && (
            <span className="px-3 py-1 bg-yellow-500/20 text-yellow-300 text-xs font-bold rounded-md">⭐ {rating.toFixed(1)}/10</span>
          )}
        </div>
        <h2 className="text-3xl md:text-5xl font-extrabold text-white mb-3 leading-tight">{title}</h2>
        <p className="text-sm md:text-base text-gray-300 mb-5 line-clamp-3">{overview}</p>
        <div>
          <button
            onClick={(e) => { e.stopPropagation(); goDetail() }}
            className="px-6 py-3 bg-indigo-500 hover:bg-indigo-600 text-white text-sm font-bold rounded-lg transition-all cursor-pointer shadow-lg shadow-indigo-500/30"
          >
            View Details
          </button>
        </div>
      </div>
    </div>
  )
}
