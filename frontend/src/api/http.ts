import axios from 'axios'
import { useAuthStore } from '../stores/auth'

export const http = axios.create({ baseURL: import.meta.env.VITE_API_BASE_URL || '' })

function isPublicRead(path: string) {
  return path.startsWith('/api/public/')
    || path === '/api/config'
    || path.startsWith('/uploads/')
}

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('ops_token')
  const path = config.url || ''
  const isAuthEndpoint = path.includes('/api/auth/login') || path.includes('/api/auth/register')
  if (token && token !== 'undefined' && token !== 'null' && !isAuthEndpoint && !isPublicRead(path)) config.headers.Authorization = `Bearer ${token}`
  return config
})

http.interceptors.response.use(
  (res) => res.data,
  (error) => {
    const path = error.config?.url || ''
    const sentAuth = Boolean(error.config?.headers?.Authorization)
    if (error.response?.status === 401 && sentAuth && !isPublicRead(path)) {
      const auth = useAuthStore()
      auth.logout()
    }
    return Promise.reject(error.response?.data || error)
  }
)
