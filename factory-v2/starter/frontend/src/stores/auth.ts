import { defineStore } from 'pinia'
import { http } from '../api/http'

export type CurrentUser = {
  id: number
  username: string
  email: string
  displayName: string
  enabled: boolean
  roles: string[]
  permissions: string[]
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('ops_token') || '',
    user: null as CurrentUser | null
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token),
    can: (state) => (permission: string) => state.user?.permissions?.includes(permission)
  },
  actions: {
    async login(username: string, password: string) {
      this.logout()
      const res = await http.post<any, { success: boolean; data: { token: string; user: CurrentUser } }>('/api/auth/login', { username, password }, { authContext: 'LOGIN_CREDENTIAL_SUBMISSION' } as any)
      this.token = res.data.token
      this.user = res.data.user
      localStorage.setItem('ops_token', this.token)
    },
    async loadMe() {
      if (!this.token) return
      const res = await http.get<any, { data: CurrentUser }>('/api/auth/me')
      this.user = res.data
    },
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem('ops_token')
    }
  }
})
