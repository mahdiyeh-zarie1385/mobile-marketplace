// Hardcoded for local development. Do not use VITE_API_BASE_URL here:
// a wrong env value previously redirected requests to /v1/models (404).
const API_BASE = 'http://127.0.0.1:8000/api/v1'

// Log only the error envelope (never tokens, headers, or request bodies).
function errorDetails(payload: unknown): Record<string, unknown> {
  const body = (payload ?? {}) as {
    error?: { code?: unknown; message?: unknown }
    detail?: unknown
  }
  const code = body.error?.code
  const message = body.error?.message ?? body.detail
  return {
    ...(typeof code === 'string' ? { code } : {}),
    ...(message !== undefined ? { message } : {}),
  }
}

let authToken: string | null = null

export function setAuthToken(token: string | null): void {
  authToken = token
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  token: string | null = null,
): Promise<T> {
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string> | undefined),
  }
  const bearer = token ?? authToken
  if (bearer) {
    headers.Authorization = `Bearer ${bearer}`
  }

  const response = await fetch(`${API_BASE}${path}`, { ...options, headers })
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    console.error('[api]', path, response.status, errorDetails(body))
    const error = new Error('Request failed') as Error & {
      response?: { status: number; data: unknown }
    }
    error.response = { status: response.status, data: body }
    throw error
  }
  if (response.status === 204) {
    return undefined as T
  }
  return (await response.json()) as T
}

export const apiClient = {
  post<T>(path: string, payload: unknown): Promise<T> {
    return request<T>(path, { method: 'POST', body: JSON.stringify(payload) })
  },
  get<T>(path: string, token?: string): Promise<T> {
    return request<T>(path, { method: 'GET' }, token ?? null)
  },
  put<T>(path: string, payload: unknown): Promise<T> {
    return request<T>(path, { method: 'PUT', body: JSON.stringify(payload) })
  },
  delete<T>(path: string): Promise<T> {
    return request<T>(path, { method: 'DELETE' })
  },
}
