import { apiClient } from '../../services/api/client'
import type { AdminPage, AdminProduct, AdminSeller, AdminUser } from './types'

export const adminApi = {
  listUsers(): Promise<AdminPage<AdminUser>> {
    return apiClient.get<AdminPage<AdminUser>>('/admin/users?page=1&page_size=100')
  },
  listSellers(): Promise<AdminPage<AdminSeller>> {
    return apiClient.get<AdminPage<AdminSeller>>('/admin/sellers?page=1&page_size=100')
  },
  listProducts(): Promise<AdminPage<AdminProduct>> {
    return apiClient.get<AdminPage<AdminProduct>>('/admin/products?page=1&page_size=100')
  },
  approveSeller(id: string): Promise<AdminSeller> {
    return apiClient.post<AdminSeller>(`/admin/sellers/${encodeURIComponent(id)}/approve`, {})
  },
  rejectSeller(id: string, reason: string): Promise<AdminSeller> {
    return apiClient.post<AdminSeller>(`/admin/sellers/${encodeURIComponent(id)}/reject`, {
      reason,
    })
  },
  removeProduct(id: string): Promise<void> {
    return apiClient.delete<void>(`/admin/products/${encodeURIComponent(id)}`)
  },
}
