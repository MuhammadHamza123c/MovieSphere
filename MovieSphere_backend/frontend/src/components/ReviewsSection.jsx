import { useEffect, useState } from 'react'
import { fetchReviews } from '../api/endpoints'

function Stars({ value }) {
  const filled = Math.round((value || 0) / 2)
  return (
    <div className="flex gap-0.5 text-sm leading-none">
      {[1, 2, 3, 4, 5].map(i => (
        <span key={i} className={i <= filled ? 'text-yellow-400' : 'text-[var(--text-muted)]'}>★</span>
      ))}
    </div>
  )
}

export default function ReviewsSection({ mediaType, id, refreshKey = 0 }) {
  const [reviews, setReviews] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    fetchReviews(mediaType, id)
      .then(list => { if (!cancelled) { setReviews(list); setLoading(false) } })
      .catch(() => { if (!cancelled) setLoading(false) })
    return () => { cancelled = true }
  }, [mediaType, id, refreshKey])

  if (loading || reviews.length === 0) return null

  return (
    <section id="tmdb-reviews" className="mt-10 mb-12 scroll-mt-20">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-xl font-bold text-gray-100">Reviews from TMDB</h3>
        <span className="px-2.5 py-0.5 bg-indigo-500/20 text-indigo-300 rounded-md text-xs font-semibold">{reviews.length}</span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {reviews.map((r, i) => (
          <article
            key={`${r.author}-${i}`}
            className="flex flex-col p-5 rounded-2xl bg-[var(--bg-secondary)] border border-[var(--border-primary)] hover:border-indigo-400/30 hover:shadow-lg hover:shadow-indigo-500/5 transition-all"
          >
            <div className="flex items-center gap-3">
              {r.avatar ? (
                <img src={r.avatar} alt="" loading="lazy" className="w-9 h-9 rounded-full object-cover bg-[var(--bg-tertiary)]" />
              ) : (
                <div className="w-9 h-9 rounded-full bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center text-white text-sm font-bold">
                  {r.author[0]?.toUpperCase()}
                </div>
              )}
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2 min-w-0">
                  <span className="text-sm font-semibold text-[var(--text-primary)] truncate">{r.author}</span>
                  {r.source === 'MovieSphere' && (
                    <span className="flex-shrink-0 px-1.5 py-0.5 rounded bg-indigo-500/20 text-indigo-300 text-[10px] font-semibold">MovieSphere</span>
                  )}
                </div>
                <div className="flex items-center gap-2 text-[11px] text-[var(--text-muted)] mt-0.5">
                  <Stars value={r.rating} />
                  {r.rating ? <span>{r.rating}/10</span> : null}
                  {r.created_at && <span>· {r.created_at}</span>}
                </div>
              </div>
            </div>

            <p className="mt-3 text-sm text-[var(--text-secondary)] leading-relaxed">{r.excerpt}</p>

          </article>
        ))}
      </div>
      <p className="mt-4 text-[11px] text-[var(--text-muted)]">TMDB reviews are provided by The Movie Database (TMDB). MovieSphere reviews are written by our users.</p>
    </section>
  )
}
