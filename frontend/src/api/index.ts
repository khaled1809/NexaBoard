import type {
  Activity,
  AuthResponse,
  Comment,
  DashboardData,
  PaginatedResponse,
  Project,
  ProjectPayload,
  Task,
  TaskPayload,
  TaskStatus,
  User,
  UserRole,
} from '@/types'

import { apiClient } from './client'

export const authApi = {
  login: (payload: { email: string; password: string }) =>
    apiClient.post<AuthResponse>('/auth/login/', payload).then(({ data }) => data),
  register: (payload: { email: string; first_name: string; last_name: string; password: string }) =>
    apiClient.post<AuthResponse>('/auth/register/', payload).then(({ data }) => data),
  refresh: () => apiClient.post<AuthResponse>('/auth/refresh/').then(({ data }) => data),
  logout: () => apiClient.post('/auth/logout/'),
  me: () => apiClient.get<User>('/auth/me/').then(({ data }) => data),
  updateProfile: (payload: Partial<Pick<User, 'first_name' | 'last_name' | 'job_title' | 'avatar_url'>>) =>
    apiClient.patch<User>('/auth/me/', payload).then(({ data }) => data),
  requestPasswordReset: (email: string) =>
    apiClient.post<{ message: string; debug_reset?: { url: string } }>('/auth/password-reset/', { email }).then(({ data }) => data),
  confirmPasswordReset: (payload: { uid: string; token: string; new_password: string }) =>
    apiClient.post<{ message: string }>('/auth/password-reset/confirm/', payload).then(({ data }) => data),
}

export const projectsApi = {
  list: (params?: Record<string, string | number | undefined>) =>
    apiClient.get<PaginatedResponse<Project>>('/projects/', { params }).then(({ data }) => data),
  get: (id: number) => apiClient.get<Project>(`/projects/${id}/`).then(({ data }) => data),
  create: (payload: ProjectPayload) => apiClient.post<Project>('/projects/', payload).then(({ data }) => data),
  update: (id: number, payload: Partial<ProjectPayload>) =>
    apiClient.patch<Project>(`/projects/${id}/`, payload).then(({ data }) => data),
  remove: (id: number) => apiClient.delete(`/projects/${id}/`),
  activity: (id: number) => apiClient.get<Activity[]>(`/projects/${id}/activity/`).then(({ data }) => data),
  addMember: (id: number, userId: number, role: 'MANAGER' | 'MEMBER' = 'MEMBER') =>
    apiClient.post(`/projects/${id}/members/add/`, { user_id: userId, role }).then(({ data }) => data),
  removeMember: (id: number, userId: number) =>
    apiClient.post(`/projects/${id}/members/remove/`, { user_id: userId, role: 'MEMBER' }),
}

export const tasksApi = {
  list: (params?: Record<string, string | number | undefined>) =>
    apiClient.get<PaginatedResponse<Task>>('/tasks/', { params }).then(({ data }) => data),
  create: (payload: TaskPayload) => apiClient.post<Task>('/tasks/', payload).then(({ data }) => data),
  update: (id: number, payload: Partial<TaskPayload>) =>
    apiClient.patch<Task>(`/tasks/${id}/`, payload).then(({ data }) => data),
  remove: (id: number) => apiClient.delete(`/tasks/${id}/`),
  move: (id: number, status: TaskStatus, position: number) =>
    apiClient.post<Task>(`/tasks/${id}/move/`, { status, position }).then(({ data }) => data),
  comments: (id: number) => apiClient.get<Comment[]>(`/tasks/${id}/comments/`).then(({ data }) => data),
  addComment: (id: number, body: string) =>
    apiClient.post<Comment>(`/tasks/${id}/comments/`, { body }).then(({ data }) => data),
  updateComment: (id: number, body: string) =>
    apiClient.patch<Comment>(`/comments/${id}/`, { body }).then(({ data }) => data),
  removeComment: (id: number) => apiClient.delete(`/comments/${id}/`),
}

export const dashboardApi = {
  get: () => apiClient.get<DashboardData>('/dashboard/').then(({ data }) => data),
}

export const usersApi = {
  list: (params?: Record<string, string | number | undefined>) =>
    apiClient.get<PaginatedResponse<User>>('/users/', { params }).then(({ data }) => data),
  updateRole: (id: number, role: UserRole) =>
    apiClient.patch<User>(`/users/${id}/`, { role }).then(({ data }) => data),
  deactivate: (id: number) => apiClient.delete(`/users/${id}/`),
}
