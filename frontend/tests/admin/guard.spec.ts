import { describe, expect, it } from 'vitest'

import { hasAdminRole } from '../../src/modules/admin/guard'
import { router } from '../../src/router'

describe('admin route guard', () => {
  it('recognizes only users with the admin role', () => {
    expect(hasAdminRole(['admin'])).toBe(true)
    expect(hasAdminRole(['buyer', 'admin'])).toBe(true)
    expect(hasAdminRole(['buyer'])).toBe(false)
    expect(hasAdminRole(['seller'])).toBe(false)
    expect(hasAdminRole([])).toBe(false)
  })

  it('registers /admin as an authenticated admin-only route', () => {
    const route = router.getRoutes().find((candidate) => candidate.path === '/admin')

    expect(route).toBeDefined()
    expect(route?.meta.requiresAuth).toBe(true)
    expect(route?.meta.requiresAdmin).toBe(true)
  })
})
