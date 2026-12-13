import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

const STORAGE_KEY = 'marketplace_cart_v1'

export interface CartItem {
  id: string
  title: string
  price: string
  currency: string
  quantity: number
}

function load(): CartItem[] {
  try {
    const raw = window.localStorage?.getItem(STORAGE_KEY)
    return raw ? (JSON.parse(raw) as CartItem[]) : []
  } catch {
    return []
  }
}

export function toMinorUnits(price: string): number {
  const [major, minor = ''] = price.trim().split('.')
  return Number(major) * 100 + Number((minor + '00').slice(0, 2))
}

export function formatMinor(amount: number, currency: string): string {
  if (currency === 'IRR' || currency === 'JPY') return String(amount)
  return `${Math.floor(amount / 100)}.${String(amount % 100).padStart(2, '0')}`
}

export const useCartStore = defineStore('cart', () => {
  const items = ref<CartItem[]>(load())

  function persist(): void {
    try {
      window.localStorage?.setItem(STORAGE_KEY, JSON.stringify(items.value))
    } catch {
      // Persistence is best-effort.
    }
  }

  function add(item: CartItem): void {
    const existing = items.value.find((entry) => entry.id === item.id)
    if (existing) existing.quantity += item.quantity
    else items.value.push({ ...item })
    persist()
  }

  function remove(id: string): void {
    items.value = items.value.filter((item) => item.id !== id)
    persist()
  }

  const totalMinorUnits = computed(() =>
    items.value.reduce(
      (sum, item) => sum + toMinorUnits(item.price) * item.quantity,
      0,
    ),
  )
  const currency = computed(() => items.value[0]?.currency ?? 'IRR')

  return { items, add, remove, totalMinorUnits, currency }
})
