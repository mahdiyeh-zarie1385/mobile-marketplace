import { apiClient } from '../../services/api/client'
import type {
  PublicSellerProfile,
  SellerProfile,
  SellerProfilePayload,
} from './types'

export const sellerApi = {
  create(payload: SellerProfilePayload): Promise<SellerProfile> {
    return apiClient.post<SellerProfile>('/sellers/me', payload)
  },
  getMine(): Promise<SellerProfile> {
    return apiClient.get<SellerProfile>('/sellers/me')
  },
  update(payload: SellerProfilePayload): Promise<SellerProfile> {
    return apiClient.put<SellerProfile>('/sellers/me', payload)
  },
  getBySlug(slug: string): Promise<PublicSellerProfile> {
    return apiClient.get<PublicSellerProfile>(`/sellers/${encodeURIComponent(slug)}`)
  },
}
