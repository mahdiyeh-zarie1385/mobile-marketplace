import { expect, test } from '@playwright/test'

const adminEmail = process.env.E2E_ADMIN_EMAIL
const adminPassword = process.env.E2E_ADMIN_PASSWORD

test.skip(!adminEmail || !adminPassword, 'Set E2E_ADMIN_EMAIL and E2E_ADMIN_PASSWORD')

test('Admin: Login -> Admin Dashboard -> View Users', async ({ page }) => {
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
})
