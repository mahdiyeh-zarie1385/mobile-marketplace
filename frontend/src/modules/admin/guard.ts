export const ADMIN_ROLE = 'admin'

export function hasAdminRole(roles: string[]): boolean {
  return roles.includes(ADMIN_ROLE)
}
