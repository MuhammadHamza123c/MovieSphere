import { Outlet, useLocation } from 'react-router-dom'
import Sidebar from './Sidebar'
import TopBar from './TopBar'
import HeroBackground from '../HeroBackground'

export default function AppLayout() {
  const { pathname } = useLocation()
  const showSearch = pathname === '/home' || pathname === '/shows' || pathname.startsWith('/search')
  const showHero = pathname === '/home' || pathname === '/shows'
  const heroType = pathname === '/shows' ? 'tv' : 'movie'

  return (
    <div className="flex min-h-screen bg-[var(--bg-primary)]">
      <Sidebar />
      <main className="relative flex-1 p-4 md:p-6 pb-12 overflow-x-hidden min-w-0 pt-14 md:pt-6">
        {showHero && <HeroBackground type={heroType} />}
        {showSearch && (
          <div className="relative z-30">
            <TopBar />
          </div>
        )}
        <div className="relative z-10">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
