import { expect, test, type Page } from '@playwright/test'

const PASSWORD = 'StrongSeller123'
const email = `seller-${Date.now()}-${Math.floor(Math.random() * 10000)}@example.com`

// The JWT is deliberately held in memory only. A full page.goto() would clear it,
// so navigate through the router's history API instead of reloading the app.
async function spaNavigate(page: Page, path: string): Promise<void> {
  await page.evaluate((to) => {
    window.history.pushState({}, '', to)
    window.dispatchEvent(new PopStateEvent('popstate'))
  }, path)
}

test('Seller: Register -> Login -> Create Profile', async ({ page }) => {
  // Register + auto-login (F-002/F-023).
  await page.goto('/register')
  await page.getByLabel('ایمیل', { exact: true }).fill(email)
  await page.getByLabel('رمز عبور', { exact: true }).fill(PASSWORD)
  await page.getByLabel('تکرار رمز عبور').fill(PASSWORD)
  await page.getByRole('button', { name: 'ثبت نام' }).click()
  await expect(page).toHaveURL(/\/dashboard$/)

  // Create seller profile (F-003): status becomes pending and seller role is granted.
  await spaNavigate(page, '/sellers/me/edit')
  await page.locator('input[name="name"]').fill('فروشنده تست')
  await page
    .locator('input[name="shop_name"]')
    .fill(`فروشگاه تست ${Date.now()}`)
  await page.locator('textarea[name="bio"]').fill('لوازم جانبی با کیفیت')
  await page.locator('input[name="email"]').fill(email)
  await page.getByRole('button', { name: 'Save profile' }).click()

  await expect(page.getByTestId('success')).toBeVisible()
  await expect(page.getByTestId('storefront-link')).toBeVisible()

  // Login leg: re-login so the newly granted seller role is reflected in the token.
  await page.getByTestId('logout').click()
  await expect(page).toHaveURL(/\/login$/)
  await page.getByLabel('ایمیل', { exact: true }).fill(email)
  await page.getByLabel('رمز عبور', { exact: true }).fill(PASSWORD)
  await page.getByRole('button', { name: 'ورود', exact: true }).click()

  await expect(page).toHaveURL(/\/seller\/dashboard$/)
  await expect(page.getByTestId('products-link')).toBeVisible()
  await expect(page.getByTestId('seller-stat').first()).toBeVisible()
})
