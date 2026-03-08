import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE || '/api'
})

api.interceptors.request.use((config) => {
  const raw = localStorage.getItem('shopalytics-session')
  if (raw) {
    const session = JSON.parse(raw)
    config.headers.Authorization = `Bearer ${session.access_token}`
  }
  return config
})

export default api
