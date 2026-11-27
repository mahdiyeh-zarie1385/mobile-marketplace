export const BUYER_DASHBOARD_PATH = '/dashboard'
export const SELLER_DASHBOARD_PATH = '/seller/dashboard'

export function dashboardPathForRoles(roles: string[]): string {
  return roles.includes('seller') ? SELLER_DASHBOARD_PATH : BUYER_DASHBOARD_PATH
}
