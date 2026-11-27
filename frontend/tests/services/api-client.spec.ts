import { beforeEach, describe, expect, it, vi } from 'vitest'

import { authApi } from '../../src/modules/auth/api'
import { apiClient, setAuthToken } from '../../src/services/api/client'

describe('API client base URL', () => {
  beforeEach(() => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: async () => ({}),
      }),
    )
    setAuthToken(null)
  })

  it('sends POST /auth/login to the correct backend URL', async () => {
    await authApi.login({ email: 'buyer@example.com', password: 'secret' })

    expect(fetch).toHaveBeenCalledWith(
      'http://127.0.0.1:8000/api/v1/auth/login',
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({ email: 'buyer@example.com', password: 'secret' }),
      }),
    )
  })

  it('sends POST /auth/register to the correct backend URL', async () => {
    await authApi.register({ email: 'buyer@example.com', password: 'secret' })

    expect(fetch).toHaveBeenCalledWith(
      'http://127.0.0.1:8000/api/v1/auth/register',
      expect.objectContaining({ method: 'POST' }),
    )
  })

  it('uses the same base URL for authenticated GET requests', async () => {
    await apiClient.get('/users/me', 'jwt-token')

    expect(fetch).toHaveBeenCalledWith(
      'http://127.0.0.1:8000/api/v1/users/me',
      expect.objectContaining({
        method: 'GET',
        headers: expect.objectContaining({ Authorization: 'Bearer jwt-token' }),
      }),
    )
  })

  it('ignores VITE_API_BASE_URL and always targets the local backend', async () => {
    vi.stubEnv('VITE_API_BASE_URL', 'http://wrong.example/v1/models')
    vi.resetModules()

    const { authApi: freshAuthApi } = await import('../../src/modules/auth/api')
    await freshAuthApi.login({ email: 'buyer@example.com', password: 'secret' })

    expect(fetch).toHaveBeenCalledWith(
      'http://127.0.0.1:8000/api/v1/auth/login',
      expect.objectContaining({ method: 'POST' }),
    )

    vi.unstubAllEnvs()
  })
})
