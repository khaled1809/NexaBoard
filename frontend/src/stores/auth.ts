import { defineStore } from 'pinia'

import { authApi } from '@/api'
import { getApiErrorMessage, setAccessToken } from '@/api/client'
import type { User } from '@/types'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null as User | null,
    initialized: false,
    loading: false,
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.user),
    isAdmin: (state) => state.user?.role === 'ADMIN',
    canManageProjects: (state) => state.user?.role === 'ADMIN' || state.user?.role === 'MANAGER',
  },
  actions: {
    applySession(access: string, user: User) {
      setAccessToken(access)
      this.user = user
    },
    clearSession() {
      setAccessToken(null)
      this.user = null
      this.initialized = true
    },
    async bootstrap() {
      if (this.initialized) return
      this.loading = true
      try {
        const session = await authApi.refresh()
        this.applySession(session.access, session.user)
      } catch {
        this.clearSession()
      } finally {
        this.initialized = true
        this.loading = false
      }
    },
    async login(email: string, password: string) {
      this.loading = true
      try {
        const session = await authApi.login({ email, password })
        this.applySession(session.access, session.user)
      } catch (error) {
        throw new Error(getApiErrorMessage(error, 'Connexion impossible. Vérifiez vos identifiants.'))
      } finally {
        this.loading = false
        this.initialized = true
      }
    },
    async register(payload: { email: string; first_name: string; last_name: string; password: string }) {
      this.loading = true
      try {
        const session = await authApi.register(payload)
        this.applySession(session.access, session.user)
      } catch (error) {
        throw new Error(getApiErrorMessage(error, "L'inscription n'a pas pu être finalisée."))
      } finally {
        this.loading = false
        this.initialized = true
      }
    },
    async logout() {
      try {
        await authApi.logout()
      } finally {
        this.clearSession()
      }
    },
    async updateProfile(payload: Partial<Pick<User, 'first_name' | 'last_name' | 'job_title' | 'avatar_url'>>) {
      this.user = await authApi.updateProfile(payload)
      return this.user
    },
  },
})
