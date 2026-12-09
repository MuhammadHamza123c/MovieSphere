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

export default function ReviewsSection({ mediaType, id }) {
  const [reviews, setReviews] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    fetchReviews(mediaType, id)
      .then(list => { if (!cancelled) { setReviews(list); setLoading(false) } })
      .catch(() => { if (!cancelled) setLoading(false) })
    return () => { cancelled = true }
  }, [mediaType, id])

  if (loading || reviews.length === 0) return null

  return (
    <section id="reviews" className="mb-10 scroll-mt-20">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-bold text-[var(--text-primary)]">Reviews</h3>
        <span className="text-xs text-[var(--text-muted)]">Top {reviews.length} from TMDB</span>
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
                <div className="text-sm font-semibold text-[var(--text-primary)] truncate">{r.author}</div>
                <div className="flex items-center gap-2 text-[11px] text-[var(--text-muted)] mt-0.5">
                  <Stars value={r.rating} />
                  {r.rating ? <span>{r.rating}/10</span> : null}
                  {r.created_at && <span>· {r.created_at}</span>}
                </div>
              </div>
            </div>

            <p className="mt-3 text-sm text-[var(--text-secondary)] leading-relaxed">{r.excerpt}</p>

            {r.url && (
              <a
                href={r.url}
                target="_blank"
                rel="noopener noreferrer"
                className="mt-4 self-start text-xs font-semibold text-indigo-400 hover:text-indigo-300"
              >
                Read full review on TMDB &nearr;
              </a>
            )}
          </article>
        ))}
      </div>
    </section>
  )
}
