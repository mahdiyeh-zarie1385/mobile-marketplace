import { expect, test } from '@playwright/test'

const backend = 'http://127.0.0.1:8000/api/v1'
const adminEmail = process.env.E2E_ADMIN_EMAIL
const adminPassword = process.env.E2E_ADMIN_PASSWORD
const buyerPassword = 'StrongBuyer123'
const buyerEmail = `coupon-buyer-${Date.now()}@example.com`
const code = `E2E${Date.now().toString().slice(-8)}`
const expiry = new Date(Date.now() + 30 * 86_400_000).toISOString().slice(0, 10)

test.skip(!adminEmail || !adminPassword, 'Set E2E_ADMIN_EMAIL and E2E_ADMIN_PASSWORD')

async function adminToken(request: import('@playwright/test').APIRequestContext): Promise<string> {
  const response = await request.post(`${backend}/auth/login`, {
    data: { email: adminEmail!, password: adminPassword! },
  })
  expect(response.ok()).toBeTruthy()
  return (await response.json()).access_token as string
}

test('Admin: Login -> Coupons tab -> Create -> Deactivate', async ({ page }) => {
  await page.goto('/login')
  await page.getByLabel('ایمیل', { exact: true }).fill(adminEmail!)
  await page.getByLabel('رمز عبور', { exact: true }).fill(adminPassword!)
  await page.getByRole('button', { name: 'ورود', exact: true }).click()

  await expect(page).toHaveURL(/\/admin$/)
  await page.getByTestId('tab-coupons').click()

  await page.getByTestId('coupon-code').fill(code.toLowerCase())
  await page.getByTestId('coupon-percentage').fill('25')
  await page.getByTestId('coupon-expiry').fill(expiry)
  await page.getByTestId('create-coupon').click()

  const row = page.locator('[data-test="coupon-row"]').filter({ hasText: code })
  await expect(row).toBeVisible()
  await expect(row).toContainText('فعال')

  await row.getByTestId('deactivate-coupon').click()
  await expect(row).toContainText('غیرفعال')
})

test('Buyer: Cart -> Apply valid coupon -> Apply invalid coupon', async ({
  page,
  request,
}) => {
  // Seed a real coupon through the authoritative admin API (F-032).
  const token = await adminToken(request)
  const created = await request.post(`${backend}/admin/coupons`, {
    headers: { Authorization: `Bearer ${token}` },
    data: { code, discount_percentage: 25, expiry_date: expiry },
  })
  expect(created.ok()).toBeTruthy()

  // Register (auto-login) so the authenticated /cart route is reachable.
  await page.goto('/register')
  await page.getByLabel('ایمیل', { exact: true }).fill(buyerEmail)
  await page.getByLabel('رمز عبور', { exact: true }).fill(buyerPassword)
  await page.getByLabel('تکرار رمز عبور').fill(buyerPassword)
  await page.getByRole('button', { name: 'ثبت نام' }).click()
  await expect(page).toHaveURL(/\/dashboard$/)

  // The cart is client-side; seed one line item before the app boots.
  await page.addInitScript(() => {
    window.localStorage.setItem(
      'marketplace_cart_v1',
      JSON.stringify([
        {
          id: 'e2e-product',
          title: 'قاب گوشی تست',
          price: '200.00',
          currency: 'IRR',
          quantity: 1,
        },
      ]),
    )
  })

  await page.goto('/cart')
  await expect(page.getByTestId('coupon-input')).toBeVisible()

  // 20000 minor units with a 25% discount => 15000.
  await page.getByTestId('coupon-input').fill(code.toLowerCase())
  await page.getByTestId('apply-coupon').click()
  await expect(page.getByTestId('coupon-success')).toContainText('15000')

  // Invalid codes show a stable error instead of changing the total.
  await page.getByTestId('coupon-input').fill('NOTACODE')
  await page.getByTestId('apply-coupon').click()
  await expect(page.getByTestId('coupon-error')).toBeVisible()
})
