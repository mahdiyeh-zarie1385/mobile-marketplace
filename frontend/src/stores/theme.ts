import { defineStore } from 'pinia'
import { ref } from 'vue'

const STORAGE_KEY = 'marketplace-theme'

function readStoredTheme(): boolean | null {
  try {
    const value = window.localStorage?.getItem(STORAGE_KEY)
    if (value === 'dark') return true
    if (value === 'light') return false
  } catch {
    // localStorage may be unavailable (private mode / tests).
  }
  return null
}

export const useThemeStore = defineStore('theme', () => {
  const stored = readStoredTheme()
  const prefersDark =
    typeof window.matchMedia === 'function' &&
    window.matchMedia('(prefers-color-scheme: dark)').matches

  const isDark = ref<boolean>(stored ?? prefersDark)

  function apply(): void {
    document.documentElement.classList.toggle('dark', isDark.value)
  }

  function toggle(): void {
    isDark.value = !isDark.value
    apply()
    try {
      window.localStorage?.setItem(STORAGE_KEY, isDark.value ? 'dark' : 'light')
    } catch {
      // Persisting the preference is best-effort.
    }
  }

  apply()

  return { isDark, toggle }
})
