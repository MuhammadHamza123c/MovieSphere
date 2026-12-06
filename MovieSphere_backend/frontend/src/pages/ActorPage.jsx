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
  const upcoming = data.Upcoming || []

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
              <img src={profileUrl} alt={name} className="w-full aspect-[2/3] object-cover object-top rounded-2xl shadow-2xl ring-1 ring-white/20 bg-[#1e2040]" />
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

      {/* Biography (left) and Upcoming (right) */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-8 mb-10">
        <div className="lg:col-span-3">
          <h3 className="text-lg font-bold text-[var(--text-primary)] mb-3">Biography</h3>
          <p className="text-sm text-[var(--text-secondary)] leading-relaxed whitespace-pre-line">{bio}</p>
        </div>

        <div className="lg:col-span-2">
          <h3 className="text-lg font-bold text-[var(--text-primary)] mb-3">Upcoming</h3>
          {upcoming.length > 0 ? (
            <div className="flex flex-col gap-4">
              {upcoming.map(u => (
                <button
                  key={`${u.Media_type}-${u.Id}`}
                  onClick={() => navigate(`/${u.Media_type === 'tv' ? 'tv' : 'movie'}/${u.Id}`)}
                  className="group flex items-center gap-5 p-4 rounded-2xl text-left cursor-pointer bg-[var(--bg-secondary)] border border-[var(--border-primary)] hover:border-indigo-400/40 hover:shadow-lg hover:shadow-indigo-500/10 transition-all"
                >
                  <div className="relative w-36 md:w-44 flex-shrink-0 aspect-[2/3] rounded-xl overflow-hidden bg-[var(--bg-tertiary)] ring-1 ring-white/10">
                    {u.Poster_path ? (
                      <img src={u.Poster_path} alt={u.Title} loading="lazy" className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105" />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center text-[10px] text-[var(--text-muted)] p-2 text-center">{u.Title}</div>
                    )}
                  </div>
                  <div className="min-w-0 flex-1">
                    <span className="inline-block mb-2 px-2 py-0.5 rounded-md bg-indigo-500 text-white text-[10px] font-bold uppercase tracking-wide">
                      {u.Media_type === 'tv' ? 'TV Show' : 'Movie'} · Soon
                    </span>
                    <div className="text-base md:text-lg font-bold text-[var(--text-primary)] leading-snug">{u.Title}</div>
                    <div className="text-sm text-[var(--text-muted)] mt-2">{u.Release_date}</div>
                  </div>
                </button>
              ))}
            </div>
          ) : (
            <p className="text-sm text-[var(--text-muted)]">No upcoming releases announced yet.</p>
          )}
        </div>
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
