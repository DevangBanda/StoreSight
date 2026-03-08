import { Routes, Route, Navigate } from 'react-router-dom'
import { useMemo, useState } from 'react'
import { AuthContext } from './utils/auth'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'

export default function App() {
  const [session, setSession] = useState(() => {
    const raw = localStorage.getItem('shopalytics-session')
    return raw ? JSON.parse(raw) : null
  })

  const value = useMemo(() => ({
    session,
    login: (next) => {
      localStorage.setItem('shopalytics-session', JSON.stringify(next))
      setSession(next)
    },
    logout: () => {
      localStorage.removeItem('shopalytics-session')
      setSession(null)
    }
  }), [session])

  return (
    <AuthContext.Provider value={value}>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/" element={session ? <DashboardPage /> : <Navigate to="/login" replace />} />
      </Routes>
    </AuthContext.Provider>
  )
}
