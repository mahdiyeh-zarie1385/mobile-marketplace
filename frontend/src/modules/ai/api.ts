import { apiClient } from '../../services/api/client'

export interface AiResponse {
  answer?: string
  description?: string
  ai_mode: string
}

export const aiApi = {
  generateDescription(title: string): Promise<AiResponse> {
    return apiClient.post<AiResponse>('/ai/description', { title })
  },
  ask(question: string): Promise<AiResponse> {
    return apiClient.post<AiResponse>('/ai/chat', { question })
  },
}
