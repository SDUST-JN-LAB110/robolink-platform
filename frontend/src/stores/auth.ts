import { defineStore } from 'pinia'
import { loginApi, meApi } from '@/api/auth'
import type { Role, UserInfo } from '@/types/auth'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('access_token') || '',
    user: null as UserInfo | null,
  }),
  getters: {
    role: (state): Role | undefined => state.user?.role || (localStorage.getItem('role') as Role | null) || undefined,
    username: (state): string => state.user?.username || localStorage.getItem('username') || '',
  },
  actions: {
    async login(username: string, password: string) {
      const res = await loginApi(username, password)
      this.token = res.data.access_token
      this.user = { id: 0, username: res.data.username, role: res.data.role }
      localStorage.setItem('access_token', this.token)
      localStorage.setItem('role', res.data.role)
      localStorage.setItem('username', res.data.username)
    },
    async fetchMe() {
      const res = await meApi()
      this.user = res.data
    },
    logout() {
      this.token = ''
      this.user = null
      localStorage.removeItem('access_token')
      localStorage.removeItem('role')
      localStorage.removeItem('username')
    },
  },
})

