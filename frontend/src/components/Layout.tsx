import { Link, Outlet } from 'react-router-dom'
import { useTheme } from '../hooks/useTheme'

export function Layout() {
  const { dark, toggle } = useTheme()

  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-stone-200 bg-white/80 backdrop-blur dark:border-stone-800 dark:bg-stone-900/80 sticky top-0 z-50">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
          <Link to="/" className="flex items-center gap-2 font-semibold text-emerald-800 dark:text-emerald-400">
            <span className="text-2xl">🌾</span>
            <span>CSIP</span>
          </Link>
          <nav className="flex items-center gap-4 text-sm">
            <Link to="/" className="hover:text-emerald-700 dark:hover:text-emerald-400">
              Home
            </Link>
            <Link
              to="/analyze"
              className="rounded-lg bg-emerald-700 px-3 py-1.5 text-white hover:bg-emerald-800 dark:bg-emerald-600"
            >
              Analyze Soil
            </Link>
            <button
              type="button"
              onClick={toggle}
              className="rounded-lg border border-stone-300 px-3 py-1.5 dark:border-stone-600"
              aria-label="Toggle theme"
            >
              {dark ? '☀️' : '🌙'}
            </button>
          </nav>
        </div>
      </header>
      <main className="flex-1 mx-auto w-full max-w-6xl px-4 py-8">
        <Outlet />
      </main>
      <footer className="border-t border-stone-200 py-6 text-center text-sm text-stone-500 dark:border-stone-800">
        CSIP — Agricultural Decision Support
      </footer>
    </div>
  )
}
