import { expect, test } from '@playwright/test'

const adminEmail = process.env.E2E_ADMIN_EMAIL
const adminPassword = process.env.E2E_ADMIN_PASSWORD

test.skip(!adminEmail || !adminPassword, 'Set E2E_ADMIN_EMAIL and E2E_ADMIN_PASSWORD')

test('Admin: Login -> Admin Dashboard -> View Users -> Approve Seller', async ({
  page,
  request,
}) => {
  // Seed a pending seller through the real API so the approval action has a target.
  const sellerEmail = `pending-seller-${Date.now()}@example.com`
  const shopName = `فروشگاه در انتظار ${Date.now()}`
  const backend = 'http://127.0.0.1:8000/api/v1'

  const registered = await request.post(`${backend}/auth/register`, {
    data: { email: sellerEmail, password: 'PendingSeller123' },
  })
  expect(registered.ok()).toBeTruthy()

  const login = await request.post(`${backend}/auth/login`, {
    data: { email: sellerEmail, password: 'PendingSeller123' },
  })
  expect(login.ok()).toBeTruthy()
  const token = (await login.json()).access_token as string

  const profile = await request.post(`${backend}/sellers/me`, {
    headers: { Authorization: `Bearer ${token}` },
    data: {
      name: 'فروشنده تست',
      shop_name: shopName,
      bio: 'لوازم جانبی',
      contact_info: { email: sellerEmail },
    },
  })
  expect(profile.ok()).toBeTruthy()
  expect((await profile.json()).status).toBe('pending')

  await page.goto('/login')
  await page.getByLabel('ایمیل', { exact: true }).fill(adminEmail!)
  await page.getByLabel('رمز عبور', { exact: true }).fill(adminPassword!)
  await page.getByRole('button', { name: 'ورود', exact: true }).click()

  // Admin post-login redirect + admin-only route guard (F-010/F-023).
  await expect(page).toHaveURL(/\/admin$/)
  await expect(page.getByTestId('tab-users')).toBeVisible()
  await expect(page.getByTestId('stat-card').first()).toBeVisible()

  // View users table (F-010).
  await page.getByTestId('tab-users').click()
  await expect(page.getByTestId('table-search')).toBeVisible()
  await expect(
    page.locator('[data-test="table-row"], [data-test="empty"]').first(),
  ).toBeVisible()

  // Critical flow: admin approves a pending seller.
  await page.getByTestId('tab-sellers').click()
  const row = page.locator('[data-test="table-row"]').filter({ hasText: shopName })
  await expect(row).toBeVisible()
  await expect(row).toContainText('pending')
  await row.getByTestId('approve-seller').click()
  await expect(row).toContainText('published')
})
