import { defineStore } from 'pinia'
import { ref } from 'vue'

export interface Toast {
  id: number
  type: 'success' | 'error'
  message: string
}

let nextId = 1

export const useToastStore = defineStore('toast', () => {
  const items = ref<Toast[]>([])

  function push(type: Toast['type'], message: string): void {
    items.value.push({ id: nextId++, type, message })
  }

  function success(message: string): void {
    push('success', message)
  }

  function error(message: string): void {
    push('error', message)
  }

  function dismiss(id: number): void {
    items.value = items.value.filter((item) => item.id !== id)
  }

  return { items, success, error, dismiss }
})
