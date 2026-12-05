import { NavLink } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth'
import { useState } from 'react'
import { useTheme } from '../../context/ThemeContext'
import client from '../../api/client'
import { useCredits } from '../../hooks/useCredits'

const nav = [
  { to: '/home', label: 'Home', icon: 'M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6' },
  { to: '/shows', label: 'TV Shows', icon: 'M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z' },
  { to: '/trending', label: 'Trending', icon: 'M13 7h8m0 0v8m0-8l-8 8-4-4-6 6' },
  { to: '/favorites', label: 'Favorites', icon: 'M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z' },
  { to: '/top-rated', label: 'Top Rated', icon: 'M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z' },
  { to: '/upcoming', label: 'Upcoming', icon: 'M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z' },
  { to: '/watch-later', label: 'Watch Later', icon: 'M12 6v6h4.5m4.5 0a9 9 0 11-18 0 9 9 0 0118 0z' },
  { to: '/recommend', label: 'Recommend', icon: 'M13 7h8m0 0v8m0-8l-8 8-4-4-6 6' },
  { to: '/reels', label: 'Reels', icon: 'M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z' },
  { to: '/calendar', label: 'Calendar', icon: 'M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z' },
  { to: '/trivia', label: 'Trivia', icon: 'M12 6.042A8.967 8.967 0 006 3.75c-1.052 0-2.062.18-3 .512v14.25A8.987 8.987 0 016 18c2.305 0 4.408.867 6 2.292m0-14.25a8.966 8.966 0 016-2.292c1.052 0 2.062.18 3 .512v14.25A8.987 8.987 0 0018 18a8.967 8.967 0 00-6 2.292m0-14.25v14.25' },
]

const TRASH_ICON = 'M6 7h12M9 7V5a1 1 0 011-1h4a1 1 0 011 1v2m-7 0l1 12a2 2 0 002 2h4a2 2 0 002-2l1-12'

export default function Sidebar() {
  const { user, logout } = useAuth()
  const { theme, toggleTheme } = useTheme()
  const { credits } = useCredits()
  const [mobileOpen, setMobileOpen] = useState(false)
  const [showDeleteModal, setShowDeleteModal] = useState(false)
  const [deleting, setDeleting] = useState(false)

  const initial = (user?.username || user?.email || 'U')[0].toUpperCase()
  const displayName = user?.username || user?.email || ''

  const handleDeleteAccount = async () => {
    setDeleting(true)
    try {
      await client.delete('/auth/account')
      await logout()
    } catch (e) {
      alert('Failed to delete account: ' + (e.response?.data?.detail || e.message))
    } finally {
      setDeleting(false)
      setShowDeleteModal(false)
    }
  }

  const linkClass = ({ isActive }) =>
    `relative flex items-center gap-3 h-10 rounded-xl px-3 text-[13px] font-medium transition-all duration-200 ${
      isActive
        ? 'bg-gradient-to-r from-indigo-500/25 to-purple-500/10 text-white shadow-inner shadow-indigo-500/10'
        : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-tertiary)]'
    }`

  return (
    <>
      {/* Mobile hamburger */}
      <button
        onClick={() => setMobileOpen(true)}
        aria-label="Open menu"
        className="md:hidden fixed top-3 left-3 z-50 w-10 h-10 flex items-center justify-center msp-glass border border-[var(--border-primary)] rounded-xl text-[var(--text-secondary)] hover:text-white cursor-pointer"
      >
        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M4 6h16M4 12h16M4 18h16" />
        </svg>
      </button>

      {/* Mobile drawer */}
      {mobileOpen && (
        <div className="md:hidden fixed inset-0 z-40 bg-black/60 backdrop-blur-sm" onClick={() => setMobileOpen(false)}>
          <div
            className="fixed left-0 top-0 bottom-0 w-72 bg-[var(--bg-secondary)] border-r border-[var(--border-primary)] shadow-2xl flex flex-col"
            onClick={e => e.stopPropagation()}
          >
            <div className="flex items-center gap-3 h-16 px-5">
              <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center text-white font-black text-sm shadow-lg shadow-indigo-500/30">M</div>
              <span className="text-base font-black msp-title-gradient">MovieSphere</span>
            </div>

            <nav className="flex-1 px-3 py-2 flex flex-col gap-1 overflow-y-auto">
              {nav.map(item => (
                <NavLink key={item.to} to={item.to} onClick={() => setMobileOpen(false)} className={linkClass}>
                  {({ isActive }) => (
                    <>
                      {isActive && <span className="absolute left-0 top-2 bottom-2 w-1 rounded-r-full bg-gradient-to-b from-indigo-400 to-purple-400" />}
                      <svg className="w-[18px] h-[18px] flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.7}>
                        <path strokeLinecap="round" strokeLinejoin="round" d={item.icon} />
                      </svg>
                      {item.label}
                    </>
                  )}
                </NavLink>
              ))}
            </nav>

            {credits && (
              <div className="px-4 pb-2">
                <div className="flex items-center gap-2 px-3 h-10 rounded-xl bg-gradient-to-r from-amber-500/15 to-orange-500/10 border border-amber-500/20 text-amber-300 text-xs font-bold">
                  <span>⚡</span>
                  <span>{credits.credits_remaining}<span className="text-amber-300/60 font-medium">/100 credits</span></span>
                </div>
              </div>
            )}

            <div className="px-4 pb-3">
              <button onClick={toggleTheme} className="w-full h-10 rounded-xl border border-[var(--border-primary)] text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-tertiary)] transition-all cursor-pointer text-sm">
                {theme === 'dark' ? '☀️ Light mode' : '🌙 Dark mode'}
              </button>
            </div>

            {user && (
              <div className="border-t border-[var(--border-primary)] p-4 flex items-center gap-3">
                <div className="w-9 h-9 rounded-full bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center text-white font-bold text-sm flex-shrink-0">{initial}</div>
                <span className="text-sm text-[var(--text-secondary)] truncate flex-1">{displayName}</span>
                <button onClick={logout} className="text-xs px-3 py-1.5 rounded-lg border border-[var(--border-primary)] text-[var(--text-secondary)] hover:text-[var(--text-primary)] cursor-pointer bg-transparent">
                  Sign out
                </button>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Desktop rail: 76px wide, expands to 240px on hover over the page */}
      <aside className="hidden md:block group w-[76px] flex-shrink-0 h-screen sticky top-0 z-50">
        <div className="absolute inset-y-0 left-0 w-[76px] group-hover:w-60 overflow-hidden flex flex-col bg-[var(--bg-secondary)]/95 backdrop-blur-xl border-r border-[var(--border-primary)] shadow-xl shadow-black/20 transition-[width] duration-300 ease-out">
          {/* Logo */}
          <div className="flex items-center gap-3 h-16 px-[22px] flex-shrink-0">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center text-white font-black text-sm shadow-lg shadow-indigo-500/30 flex-shrink-0">M</div>
            <span className="hidden group-hover:inline text-base font-black msp-title-gradient whitespace-nowrap">MovieSphere</span>
          </div>

          {/* Navigation */}
          <nav className="flex-1 px-3 py-2 flex flex-col gap-1 overflow-y-auto overflow-x-hidden scrollbar-thin">
            {nav.map(item => (
              <NavLink key={item.to} to={item.to} title={item.label} className={`${linkClass({ isActive: false })}`}>
                {({ isActive }) => (
                  <div className={`w-full flex items-center justify-center group-hover:justify-start gap-3 h-10 rounded-xl px-0 group-hover:px-3 transition-all duration-200 ${
                    isActive
                      ? 'bg-gradient-to-r from-indigo-500/25 to-purple-500/10 text-white'
                      : 'text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-tertiary)]'
                  }`}>
                    {isActive && <span className="absolute left-0 top-2 bottom-2 w-1 rounded-r-full bg-gradient-to-b from-indigo-400 to-purple-400" />}
                    <svg className="w-[18px] h-[18px] flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.7}>
                      <path strokeLinecap="round" strokeLinejoin="round" d={item.icon} />
                    </svg>
                    <span className="hidden group-hover:inline text-[13px] font-medium whitespace-nowrap">{item.label}</span>
                  </div>
                )}
              </NavLink>
            ))}
          </nav>

          {/* Credits */}
          {credits && (
            <div className="px-3 pb-2">
              <div className="flex items-center justify-center group-hover:justify-start gap-2 h-10 rounded-xl px-0 group-hover:px-3 bg-gradient-to-r from-amber-500/15 to-orange-500/10 border border-amber-500/20 text-amber-300 text-xs font-bold">
                <span>⚡</span>
                <span className="group-hover:hidden">{credits.credits_remaining}</span>
                <span className="hidden group-hover:inline whitespace-nowrap">{credits.credits_remaining}<span className="text-amber-300/60 font-medium">/100 credits</span></span>
              </div>
            </div>
          )}

          {/* Theme toggle */}
          <div className="px-3 pb-2">
            <button onClick={toggleTheme} title="Toggle theme" className="w-full flex items-center justify-center group-hover:justify-start gap-3 h-10 rounded-xl px-0 group-hover:px-3 text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-tertiary)] transition-all cursor-pointer bg-transparent border-0">
              <span className="text-base leading-none">{theme === 'dark' ? '☀️' : '🌙'}</span>
              <span className="hidden group-hover:inline text-[13px] whitespace-nowrap">{theme === 'dark' ? 'Light mode' : 'Dark mode'}</span>
            </button>
          </div>

          {/* User */}
          {user && (
            <div className="border-t border-[var(--border-primary)] p-3">
              <div className="flex items-center justify-center group-hover:justify-start gap-3">
                <div className="w-9 h-9 rounded-full bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center text-white font-bold text-sm flex-shrink-0 ring-2 ring-indigo-400/20">{initial}</div>
                <div className="hidden group-hover:block min-w-0 flex-1">
                  <p className="text-xs font-semibold text-[var(--text-primary)] truncate">{displayName}</p>
                  <button onClick={logout} className="text-[11px] text-[var(--text-muted)] hover:text-[var(--text-primary)] cursor-pointer bg-transparent border-0 p-0">Sign out</button>
                </div>
              </div>
              <button
                onClick={() => setShowDeleteModal(true)}
                title="Delete account"
                className="mt-2 w-full flex items-center justify-center group-hover:justify-start gap-3 h-9 rounded-xl px-0 group-hover:px-3 text-red-400/60 hover:text-red-400 hover:bg-red-500/10 transition-all cursor-pointer bg-transparent border-0"
              >
                <svg className="w-4 h-4 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.7}>
                  <path strokeLinecap="round" strokeLinejoin="round" d={TRASH_ICON} />
                </svg>
                <span className="hidden group-hover:inline text-[12px] whitespace-nowrap">Delete account</span>
              </button>
            </div>
          )}
        </div>
      </aside>

      {showDeleteModal && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/60 backdrop-blur-sm" onClick={() => !deleting && setShowDeleteModal(false)}>
          <div className="bg-[var(--bg-secondary)] border border-red-900/40 rounded-2xl p-6 w-full max-w-sm mx-4 shadow-2xl shadow-black/50" onClick={e => e.stopPropagation()}>
            <div className="w-12 h-12 mx-auto mb-4 rounded-full bg-red-500/10 flex items-center justify-center">
              <svg className="w-6 h-6 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z" />
              </svg>
            </div>
            <h3 className="text-lg font-bold text-[var(--text-primary)] text-center mb-2">Delete Account?</h3>
            <p className="text-sm text-[var(--text-secondary)] text-center mb-6">
              This will permanently delete your account, favorites, watch later, comments, and all saved data. This cannot be undone.
            </p>
            <div className="flex gap-3">
              <button onClick={() => setShowDeleteModal(false)} disabled={deleting}
                className="flex-1 py-2.5 rounded-xl border border-[var(--border-primary)] text-sm text-[var(--text-secondary)] hover:bg-[var(--bg-tertiary)] transition-all cursor-pointer bg-transparent disabled:opacity-50">
                Cancel
              </button>
              <button onClick={handleDeleteAccount} disabled={deleting}
                className="flex-1 py-2.5 rounded-xl bg-red-500/90 hover:bg-red-600 text-white text-sm font-semibold transition-all cursor-pointer disabled:opacity-60">
                {deleting ? 'Deleting...' : 'Delete'}
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  )
}
