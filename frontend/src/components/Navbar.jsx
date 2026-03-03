import { Link, useLocation } from 'react-router-dom'
import { MessageSquare, History } from 'lucide-react'

export default function Navbar() {
  const { pathname } = useLocation()

  const linkClass = (path) =>
    `flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
      pathname === path
        ? 'bg-indigo-100 text-indigo-700'
        : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
    }`

  return (
    <nav className="sticky top-0 z-50 bg-white/80 backdrop-blur border-b border-gray-200">
      <div className="max-w-5xl mx-auto flex items-center justify-between px-4 h-14">
        <Link to="/" className="flex items-center gap-2 font-semibold text-lg text-gray-900">
          <MessageSquare className="w-5 h-5 text-indigo-600" />
          AI Interviewer
        </Link>
        <div className="flex items-center gap-1">
          <Link to="/" className={linkClass('/')}>
            <MessageSquare className="w-4 h-4" />
            New
          </Link>
          <Link to="/history" className={linkClass('/history')}>
            <History className="w-4 h-4" />
            History
          </Link>
        </div>
      </div>
    </nav>
  )
}
