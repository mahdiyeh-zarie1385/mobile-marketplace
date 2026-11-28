import { describe, expect, it } from 'vitest'

import { dashboardPathForRoles } from '../../src/modules/auth/redirect'

describe('dashboardPathForRoles', () => {
  it('sends administrators to the admin panel first', () => {
    expect(dashboardPathForRoles(['admin'])).toBe('/admin')
    expect(dashboardPathForRoles(['buyer', 'seller', 'admin'])).toBe('/admin')
  })

  it('sends sellers to the seller dashboard', () => {
    expect(dashboardPathForRoles(['seller'])).toBe('/seller/dashboard')
    expect(dashboardPathForRoles(['buyer', 'seller'])).toBe('/seller/dashboard')
  })

  it('sends buyers and unknown roles to the customer dashboard', () => {
    expect(dashboardPathForRoles(['buyer'])).toBe('/dashboard')
    expect(dashboardPathForRoles([])).toBe('/dashboard')
  })
})
