import { defineStore } from 'pinia'
import { ref } from 'vue'

import { mapAuthError } from '../core/errors'
import { authApi } from '../modules/auth/api'
import type { AuthUser } from '../modules/auth/types'
import { setAuthToken } from '../services/api/client'

export const useAuthStore = defineStore('auth', () => {
  // Access token lives in memory only; never persisted to localStorage.
  const token = ref<string | null>(null)
  const user = ref<AuthUser | null>(null)
  const busy = ref(false)
  const errorMessage = ref<string | null>(null)

  async function login(email: string, password: string): Promise<boolean> {
    errorMessage.value = null
    busy.value = true
    try {
      const result = await authApi.login({ email, password })
      token.value = result.access_token
      setAuthToken(result.access_token)
      user.value = await authApi.me(result.access_token)
      return true
    } catch (error) {
      token.value = null
      setAuthToken(null)
      user.value = null
      errorMessage.value = mapAuthError(error)
      return false
    } finally {
      busy.value = false
    }
  }

  async function register(email: string, password: string): Promise<boolean> {
    errorMessage.value = null
    busy.value = true
    try {
      await authApi.register({ email, password })
      return true
    } catch (error) {
      errorMessage.value = mapAuthError(error)
      return false
    } finally {
      busy.value = false
    }
  }

  function logout(): void {
    token.value = null
    setAuthToken(null)
    user.value = null
    errorMessage.value = null
  }

  return { token, user, busy, errorMessage, login, register, logout }
})
