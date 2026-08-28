import axios, { type AxiosError, type InternalAxiosRequestConfig } from 'axios'

import type { ApiErrorPayload, AuthResponse } from '@/types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
  headers: { 'Content-Type': 'application/json' },
})

let accessToken: string | null = null
let refreshPromise: Promise<string> | null = null

export function setAccessToken(token: string | null): void {
  accessToken = token
}

apiClient.interceptors.request.use((config) => {
  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`
  }
  return config
})

type RetryableRequest = InternalAxiosRequestConfig & { _retry?: boolean }

function canAttemptRefresh(url?: string): boolean {
  if (!url) return true
  return ![
    '/auth/login/',
    '/auth/register/',
    '/auth/refresh/',
    '/auth/password-reset/',
    '/auth/password-reset/confirm/',
  ].some((path) => url.includes(path))
}

async function refreshAccessToken(): Promise<string> {
  const { data } = await axios.post<AuthResponse>(`${API_BASE_URL}/auth/refresh/`, {}, { withCredentials: true })
  setAccessToken(data.access)
  window.dispatchEvent(new CustomEvent('auth:refreshed', { detail: data }))
  return data.access
}

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError<ApiErrorPayload>) => {
    const original = error.config as RetryableRequest | undefined
    if (error.response?.status !== 401 || !original || original._retry || !canAttemptRefresh(original.url)) {
      return Promise.reject(error)
    }

    original._retry = true
    try {
      refreshPromise ??= refreshAccessToken().finally(() => {
        refreshPromise = null
      })
      const token = await refreshPromise
      original.headers.Authorization = `Bearer ${token}`
      return apiClient(original)
    } catch (refreshError) {
      setAccessToken(null)
      window.dispatchEvent(new Event('auth:expired'))
      return Promise.reject(refreshError)
    }
  },
)

export function getApiErrorMessage(error: unknown, fallback = 'Une erreur est survenue.'): string {
  if (!axios.isAxiosError<ApiErrorPayload>(error)) return fallback
  const data = error.response?.data
  if (data?.detail) return data.detail
  if (data?.message) return data.message
  if (typeof data?.errors === 'string') return data.errors
  if (data?.errors && typeof data.errors === 'object') {
    const first = Object.values(data.errors)[0]
    if (Array.isArray(first)) return String(first[0])
    if (first) return String(first)
  }
  return fallback
}
