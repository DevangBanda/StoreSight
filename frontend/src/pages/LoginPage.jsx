import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../api/client'
import { useAuth } from '../utils/auth'

export default function LoginPage() {
  const [email, setEmail] = useState('admin@shopalytics.local')
  const [password, setPassword] = useState('ChangeMe123!')
  const [error, setError] = useState('')
  const auth = useAuth()
  const navigate = useNavigate()

  const submit = async (event) => {
    event.preventDefault()
    setError('')
    try {
      const { data } = await api.post('/auth/login', { email, password })
      auth.login(data)
      navigate('/')
    } catch {
      setError('Login failed. Check the seeded credentials.')
    }
  }

  return (
    <div className="page centered">
      <form className="auth-card" onSubmit={submit}>
        <h1>Shopalytics</h1>
        <p className="muted">Retail analytics dashboard</p>
        <label>Email</label>
        <input value={email} onChange={(e) => setEmail(e.target.value)} />
        <label>Password</label>
        <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
        {error ? <div className="error">{error}</div> : null}
        <button type="submit">Sign in</button>
      </form>
    </div>
  )
}
