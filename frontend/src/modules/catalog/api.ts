import { apiClient } from '../../services/api/client'
import type {
  CatalogList,
  CatalogParams,
  CatalogProduct,
  Product,
  ProductList,
  ProductPayload,
} from './types'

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

export const catalogApi = {
  list(params: CatalogParams): Promise<CatalogList> {
    const query = new URLSearchParams()
    const values: Record<string, string | number | null> = { ...params }
    for (const [key, value] of Object.entries(values)) {
      if (value !== '' && value !== null && value !== undefined) {
        query.set(key, String(value))
      }
    }
    return apiClient.get<CatalogList>(`/catalog/products?${query.toString()}`)
  },
  get(id: string): Promise<CatalogProduct> {
    return apiClient.get<CatalogProduct>(`/catalog/products/${encodeURIComponent(id)}`)
  },
}
