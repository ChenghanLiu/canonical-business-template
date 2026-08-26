import axios from 'axios'
import { useAuthStore } from '../stores/auth'

export const http = axios.create({ baseURL: import.meta.env.VITE_API_BASE_URL || '' })

export type AuthErrorClass = 'BAD_CREDENTIALS' | 'SESSION_EXPIRED' | 'FORBIDDEN' | 'NETWORK_ERROR' | 'UNKNOWN_AUTH_ERROR'
export type AuthRequestContext = 'LOGIN_CREDENTIAL_SUBMISSION' | 'AUTHENTICATED_API_REQUEST' | 'PUBLIC_REQUEST'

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
    const authContext = (error.config as any)?.authContext as AuthRequestContext | undefined
    const sentAuth = Boolean(error.config?.headers?.Authorization)
    const isLoginCredentialFailure = authContext === 'LOGIN_CREDENTIAL_SUBMISSION' || path.includes('/api/auth/login')
    if (error.response?.status === 401 && sentAuth && !isPublicRead(path) && !isLoginCredentialFailure) {
      const auth = useAuthStore()
      auth.logout()
    }
    const authErrorClass = classifyAuthError({ status: error.response?.status, requestPath: path, sentAuth, authContext })
    const payload = typeof error.response?.data === 'object' && error.response?.data
      ? error.response.data
      : { message: error.message }
    return Promise.reject({ ...payload, status: error.response?.status, requestPath: path, sentAuth, authContext, authErrorClass })
  }
)

export function classifyAuthError(error: any, context: 'LOGIN' | 'SESSION' = 'SESSION'): AuthErrorClass {
  const status = Number(error?.status || error?.response?.status || 0)
  const path = String(error?.requestPath || error?.config?.url || '')
  const authContext = error?.authContext || error?.config?.authContext
  if (authContext === 'LOGIN_CREDENTIAL_SUBMISSION' || context === 'LOGIN' || path.includes('/api/auth/login')) {
    if (status === 401) return 'BAD_CREDENTIALS'
  }
  if (status === 401 && error?.sentAuth) return 'SESSION_EXPIRED'
  if (status === 403) return 'FORBIDDEN'
  if (!status && (error?.request || /Network Error|Failed to fetch/i.test(String(error?.message || '')))) return 'NETWORK_ERROR'
  return 'UNKNOWN_AUTH_ERROR'
}
