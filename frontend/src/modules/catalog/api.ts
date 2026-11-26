import { apiClient } from '../../services/api/client'
import type { Product, ProductList, ProductPayload } from './types'

export const productApi = {
  list(): Promise<ProductList> {
    return apiClient.get<ProductList>('/sellers/me/products?page=1&page_size=100')
  },
  get(id: string): Promise<Product> {
    return apiClient.get<Product>(`/products/${encodeURIComponent(id)}`)
  },
  create(payload: ProductPayload): Promise<Product> {
    return apiClient.post<Product>('/products', payload)
  },
  update(id: string, payload: ProductPayload): Promise<Product> {
    return apiClient.put<Product>(`/products/${encodeURIComponent(id)}`, payload)
  },
  archive(id: string): Promise<void> {
    return apiClient.delete<void>(`/products/${encodeURIComponent(id)}`)
  },
}
