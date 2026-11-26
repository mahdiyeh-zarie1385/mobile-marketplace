import { apiClient } from '../../services/api/client'
import type {
  AuthUser,
  LoginRequest,
  LoginResponse,
  RegisterRequest,
} from './types'

export const authApi = {
  register(payload: RegisterRequest): Promise<AuthUser> {
    return apiClient.post<AuthUser>('/auth/register', payload)
  },
  login(payload: LoginRequest): Promise<LoginResponse> {
    return apiClient.post<LoginResponse>('/auth/login', payload)
  },
  me(token: string): Promise<AuthUser> {
    return apiClient.get<AuthUser>('/users/me', token)
  },
}
