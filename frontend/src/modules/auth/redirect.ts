import { hasAdminRole } from '../admin/guard'

export const ADMIN_DASHBOARD_PATH = '/admin'
export const BUYER_DASHBOARD_PATH = '/dashboard'
export const SELLER_DASHBOARD_PATH = '/seller/dashboard'

export function dashboardPathForRoles(roles: string[]): string {
  if (hasAdminRole(roles)) return ADMIN_DASHBOARD_PATH
  return roles.includes('seller') ? SELLER_DASHBOARD_PATH : BUYER_DASHBOARD_PATH
}
