import { defineStore } from 'pinia'

export type ToastTone = 'success' | 'error' | 'info'

export interface ToastMessage {
  id: number
  title: string
  message?: string
  tone: ToastTone
}

let nextId = 1

export const useUiStore = defineStore('ui', {
  state: () => ({
    toasts: [] as ToastMessage[],
  }),
  actions: {
    notify(title: string, tone: ToastTone = 'success', message?: string) {
      const toast = { id: nextId++, title, message, tone }
      this.toasts.push(toast)
      window.setTimeout(() => this.dismiss(toast.id), 4500)
    },
    dismiss(id: number) {
      this.toasts = this.toasts.filter((toast) => toast.id !== id)
    },
  },
})
