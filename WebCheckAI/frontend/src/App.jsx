import { Routes, Route, NavLink } from 'react-router-dom'
import ReadingChecker from './pages/ReadingChecker.jsx'
import Dashboard from './pages/Dashboard.jsx'

function App() {
  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="border-b border-border bg-surface-light/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 bg-gradient-to-br from-primary to-primary-light rounded-lg flex items-center justify-center text-white font-bold text-sm shadow-lg">
              AI
            </div>
            <h1 className="text-xl font-bold bg-gradient-to-r from-primary-light to-accent-blue bg-clip-text text-transparent">
              WebCheckAI
            </h1>
          </div>
          <nav className="flex gap-1">
            <NavLink
              to="/"
              className={({ isActive }) =>
                `px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${isActive
                  ? 'bg-primary/15 text-primary-light shadow-sm'
                  : 'text-text-secondary hover:text-text-primary hover:bg-surface-lighter/50'
                }`
              }
            >
              Reading Checker
            </NavLink>
            <NavLink
              to="/dashboard"
              className={({ isActive }) =>
                `px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${isActive
                  ? 'bg-primary/15 text-primary-light shadow-sm'
                  : 'text-text-secondary hover:text-text-primary hover:bg-surface-lighter/50'
                }`
              }
            >
              Dashboard
            </NavLink>
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<ReadingChecker />} />
          <Route path="/dashboard" element={<Dashboard />} />
        </Routes>
      </main>

      {/* Footer */}
      <footer className="border-t border-border py-4 text-center text-xs text-text-muted">
        WebCheckAI v1.0 — Reading Comprehension Auto-Checker
      </footer>
    </div>
  )
}

export default App
