import { defineStore } from 'pinia'

import { tasksApi } from '@/api'
import type { Comment, Task, TaskPayload, TaskStatus } from '@/types'

export const useTasksStore = defineStore('tasks', {
  state: () => ({
    items: [] as Task[],
    comments: {} as Record<number, Comment[]>,
    loading: false,
  }),
  actions: {
    async fetchForProject(projectId: number) {
      this.loading = true
      try {
        const page = await tasksApi.list({ project: projectId, page_size: 100, ordering: 'status,position' })
        this.items = page.results
        return this.items
      } finally {
        this.loading = false
      }
    },
    async create(payload: TaskPayload) {
      const task = await tasksApi.create(payload)
      this.items.push(task)
      return task
    },
    async update(id: number, payload: Partial<TaskPayload>) {
      const task = await tasksApi.update(id, payload)
      this.items = this.items.map((item) => (item.id === id ? task : item))
      return task
    },
    async remove(id: number) {
      await tasksApi.remove(id)
      this.items = this.items.filter((item) => item.id !== id)
      delete this.comments[id]
    },
    async move(id: number, status: TaskStatus, position: number) {
      const previous = this.items.map((item) => ({ ...item }))
      const task = this.items.find((item) => item.id === id)
      if (task) {
        task.status = status
        task.position = position
      }
      try {
        const updated = await tasksApi.move(id, status, position)
        this.items = this.items.map((item) => (item.id === id ? updated : item))
        return updated
      } catch (error) {
        this.items = previous
        throw error
      }
    },
    async fetchComments(taskId: number) {
      this.comments[taskId] = await tasksApi.comments(taskId)
      return this.comments[taskId]
    },
    async addComment(taskId: number, body: string) {
      const comment = await tasksApi.addComment(taskId, body)
      this.comments[taskId] = [...(this.comments[taskId] ?? []), comment]
      const task = this.items.find((item) => item.id === taskId)
      if (task) task.comments_count += 1
      return comment
    },
  },
})
