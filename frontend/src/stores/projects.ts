import { defineStore } from 'pinia'

import { projectsApi } from '@/api'
import type { Activity, Project, ProjectPayload } from '@/types'

export const useProjectsStore = defineStore('projects', {
  state: () => ({
    items: [] as Project[],
    current: null as Project | null,
    activity: [] as Activity[],
    loading: false,
  }),
  actions: {
    async fetchAll(params?: Record<string, string | number | undefined>) {
      this.loading = true
      try {
        const page = await projectsApi.list({ page_size: 100, ...params })
        this.items = page.results
        return this.items
      } finally {
        this.loading = false
      }
    },
    async fetchOne(id: number) {
      this.loading = true
      try {
        this.current = await projectsApi.get(id)
        return this.current
      } finally {
        this.loading = false
      }
    },
    async create(payload: ProjectPayload) {
      const project = await projectsApi.create(payload)
      this.items.unshift(project)
      return project
    },
    async update(id: number, payload: Partial<ProjectPayload>) {
      const project = await projectsApi.update(id, payload)
      this.items = this.items.map((item) => (item.id === id ? project : item))
      if (this.current?.id === id) this.current = project
      return project
    },
    async remove(id: number) {
      await projectsApi.remove(id)
      this.items = this.items.filter((item) => item.id !== id)
      if (this.current?.id === id) this.current = null
    },
    async fetchActivity(id: number) {
      this.activity = await projectsApi.activity(id)
      return this.activity
    },
    async addMember(projectId: number, userId: number) {
      await projectsApi.addMember(projectId, userId)
      await this.fetchOne(projectId)
    },
    async removeMember(projectId: number, userId: number) {
      await projectsApi.removeMember(projectId, userId)
      await this.fetchOne(projectId)
    },
  },
})
