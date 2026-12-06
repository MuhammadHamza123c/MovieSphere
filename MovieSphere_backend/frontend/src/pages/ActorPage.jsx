import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { fetchActor } from '../api/endpoints'
import MovieGrid from '../components/MovieGrid'

export default function ActorPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    fetchActor(id).then(d => { setData(d); setLoading(false) }).catch(() => setLoading(false))
  }, [id])

  if (loading) {
    return (
      <div className="animate-pulse space-y-4">
        <div className="h-[380px] bg-[#1a1b32] rounded-3xl" />
        <div className="h-24 bg-[#1a1b32] rounded-xl" />
        <div className="h-40 bg-[#1a1b32] rounded-xl" />
      </div>
    )
  }

  if (!data) return <div className="text-center py-20 text-[var(--text-muted)]">Actor not found</div>

  const name = data.Name || data.name || 'Unknown'
  const profile = data.Profile_pic || data.profile_path || ''
  const profileUrl = profile ? (profile.startsWith('http') ? profile : `https://image.tmdb.org/t/p/original${profile}`) : ''
  const bio = data.Biography || data.biography || 'No biography available.'
  const birthday = data.Birthday || data.birthday || ''
  const birthplace = data.Birth_place || data.birth_place || ''
  const knownFor = data.Known_for || data.known_for || ''
  const workList = data.work_list || data.work || []

  // Background: backdrop of a well-known title from their filmography
  const heroItem = workList.find(w => w.Backdrop_path) || workList[0]
  const heroImg = heroItem?.Backdrop_path || heroItem?.Poster_path || profileUrl
  const heroTitle = heroItem?.Title || heroItem?.title || ''

  return (
    <div>
      <button
        onClick={() => navigate(-1)}
        className="mb-5 px-3 py-1.5 rounded-lg text-xs border border-[var(--border-primary)] text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-tertiary)] transition-all cursor-pointer bg-transparent"
      >
        &larr; Back
      </button>

      {/* Hero: image of a famous title behind the actor's name */}
      <div className="relative overflow-hidden rounded-3xl mb-10 min-h-[360px] md:min-h-[420px] bg-[#0b0d17] ring-1 ring-white/10 shadow-2xl shadow-black/30">
        {heroImg ? (
          <img src={heroImg} alt="" className="absolute inset-0 w-full h-full object-cover object-center" />
        ) : (
          <div className="absolute inset-0 bg-gradient-to-br from-indigo-900 to-purple-900" />
        )}
        <div className="absolute inset-0 bg-gradient-to-r from-[#0b0d17] via-[#0b0d17]/80 to-[#0b0d17]/30" />
        <div className="absolute inset-0 bg-gradient-to-t from-[#0b0d17] via-[#0b0d17]/20 to-transparent" />

        <div className="relative z-10 h-full min-h-[360px] md:min-h-[420px] flex flex-col md:flex-row gap-6 md:gap-8 p-6 md:p-10 items-center md:items-end">
          <div className="flex-shrink-0 w-40 md:w-52">
            {profileUrl ? (
              <img src={profileUrl} alt={name} className="w-full aspect-[2/3] object-cover rounded-2xl shadow-2xl ring-1 ring-white/20" />
            ) : (
              <div className="w-full aspect-[2/3] rounded-2xl bg-[#1e2040] flex items-center justify-center text-5xl font-bold text-gray-500">{name[0]}</div>
            )}
          </div>

          <div className="flex-1 min-w-0 text-center md:text-left">
            <div className="text-[11px] font-bold uppercase tracking-[0.25em] text-indigo-300 mb-2">Actor</div>
            <h1 className="text-4xl md:text-6xl font-black text-white leading-tight drop-shadow-lg">{name}</h1>

            <div className="flex flex-wrap justify-center md:justify-start gap-2 mt-4 text-xs text-gray-200">
              {birthday && (
                <span className="px-3 py-1 rounded-full bg-white/10 backdrop-blur-md border border-white/10">Born {birthday}</span>
              )}
              {birthplace && (
                <span className="px-3 py-1 rounded-full bg-white/10 backdrop-blur-md border border-white/10">{birthplace}</span>
              )}
              {knownFor && (
                <span className="px-3 py-1 rounded-full bg-indigo-500/25 backdrop-blur-md border border-indigo-400/30 text-indigo-100">{knownFor}</span>
              )}
            </div>

            {heroTitle && (
              <p className="mt-5 text-xs text-gray-300">
                Featured in <span className="text-white font-semibold">{heroTitle}</span>
              </p>
            )}
          </div>
        </div>
      </div>

      <div className="mb-10 max-w-3xl">
        <h3 className="text-lg font-bold text-[var(--text-primary)] mb-3">Biography</h3>
        <p className="text-sm text-[var(--text-secondary)] leading-relaxed whitespace-pre-line">{bio}</p>
      </div>

      {workList.length > 0 && (
        <div>
          <h3 className="text-lg font-bold text-[var(--text-primary)] mb-4">Filmography</h3>
          <MovieGrid items={workList} />
        </div>
      )}
    </div>
  )
}
