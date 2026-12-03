import { expect, test } from '@playwright/test'

const PASSWORD = 'StrongBuyer123'
const email = `buyer-${Date.now()}-${Math.floor(Math.random() * 10000)}@example.com`

test('Buyer: Register -> Login -> Dashboard -> Browse Catalog', async ({ page }) => {
  // Register (F-002). Successful registration auto-logs in and redirects by role (F-023).
  await page.goto('/register')
  await page.getByLabel('ایمیل', { exact: true }).fill(email)
  await page.getByLabel('رمز عبور', { exact: true }).fill(PASSWORD)
  await page.getByLabel('تکرار رمز عبور').fill(PASSWORD)
  await page.getByRole('button', { name: 'ثبت نام' }).click()

  await expect(page).toHaveURL(/\/dashboard$/)
  await expect(page.getByTestId('catalog-link')).toBeVisible()

  // Explicit logout/login leg of the documented journey.
  await page.getByTestId('logout').click()
  await expect(page).toHaveURL(/\/login$/)

  await page.getByLabel('ایمیل', { exact: true }).fill(email)
  await page.getByLabel('رمز عبور', { exact: true }).fill(PASSWORD)
  await page.getByRole('button', { name: 'ورود', exact: true }).click()

  await expect(page).toHaveURL(/\/dashboard$/)
  await expect(page.getByTestId('buyer-stat').first()).toBeVisible()

  // Browse public catalog (F-005).
  await page.getByTestId('catalog-link').click()
  await expect(page).toHaveURL(/\/products$/)
  await expect(page.locator('input[name="q"]')).toBeVisible()
  await expect(
    page.locator('[data-test="product-card"], [data-test="empty"]').first(),
  ).toBeVisible()
})
