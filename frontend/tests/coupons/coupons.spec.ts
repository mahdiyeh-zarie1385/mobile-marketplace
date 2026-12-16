import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('../../src/modules/admin/api', () => ({
  adminApi: {
    listUsers: vi.fn(),
    listSellers: vi.fn(),
    listProducts: vi.fn(),
    approveSeller: vi.fn(),
    rejectSeller: vi.fn(),
    removeProduct: vi.fn(),
    listCoupons: vi.fn(),
    createCoupon: vi.fn(),
    deactivateCoupon: vi.fn(),
  },
}))

vi.mock('../../src/modules/cart/api', () => ({
  cartApi: { applyCoupon: vi.fn() },
}))

import { adminApi } from '../../src/modules/admin/api'
import CartPage from '../../src/modules/cart/pages/CartPage.vue'
import { useCartStore } from '../../src/stores/cart'
import AdminDashboardPage from '../../src/modules/admin/pages/AdminDashboardPage.vue'
import { cartApi } from '../../src/modules/cart/api'

const mockedAdmin = vi.mocked(adminApi)
const mockedCart = vi.mocked(cartApi)

const coupon = {
  id: 'coupon-1',
  code: 'SAZAN25',
  discount_percentage: 25,
  is_active: true,
  expiry_date: '2030-12-31',
  created_at: new Date().toISOString(),
}

describe('Coupon features', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
    mockedAdmin.listUsers.mockResolvedValue({ items: [], total: 0 } as never)
    mockedAdmin.listSellers.mockResolvedValue({ items: [], total: 0 } as never)
    mockedAdmin.listProducts.mockResolvedValue({ items: [], total: 0 } as never)
    mockedAdmin.listCoupons.mockResolvedValue({
      items: [coupon],
      total: 1,
    } as never)
  })

  it('lets the admin create and deactivate coupons', async () => {
    mockedAdmin.createCoupon.mockResolvedValue(coupon as never)
    mockedAdmin.deactivateCoupon.mockResolvedValue({
      ...coupon,
      is_active: false,
    } as never)
    const wrapper = mount(AdminDashboardPage)
    await flushPromises()

    await wrapper.get('[data-test="tab-coupons"]').trigger('click')
    await flushPromises()

    expect(wrapper.get('[data-test="coupon-row"]').text()).toContain('SAZAN25')

    await wrapper.get('[data-test="coupon-code"]').setValue('welcome10')
    await wrapper.get('[data-test="coupon-percentage"]').setValue('10')
    await wrapper.get('[data-test="coupon-expiry"]').setValue('2030-12-31')
    await wrapper.get('[data-test="create-coupon"]').trigger('click')
    await flushPromises()

    expect(mockedAdmin.createCoupon).toHaveBeenCalledWith({
      code: 'welcome10',
      discount_percentage: 10,
      expiry_date: '2030-12-31',
    })

    await wrapper.get('[data-test="deactivate-coupon"]').trigger('click')
    await flushPromises()
    expect(mockedAdmin.deactivateCoupon).toHaveBeenCalledWith(coupon.id)
  })

  it('shows the backend validation message when coupon creation is rejected', async () => {
    mockedAdmin.createCoupon.mockRejectedValue({
      response: {
        data: {
          error: {
            code: 'VALIDATION_ERROR',
            message: 'Expiry date must be YYYY-MM-DD, YYYY/MM/DD or MM/DD/YYYY.',
          },
        },
      },
    })
    const wrapper = mount(AdminDashboardPage)
    await flushPromises()

    await wrapper.get('[data-test="tab-coupons"]').trigger('click')
    await flushPromises()
    await wrapper.get('[data-test="coupon-code"]').setValue('off10')
    await wrapper.get('[data-test="coupon-percentage"]').setValue('20')
    await wrapper.get('[data-test="coupon-expiry"]').setValue('2030-12-31')
    await wrapper.get('[data-test="create-coupon"]').trigger('click')
    await flushPromises()

    expect(wrapper.get('[data-test="admin-error"]').text()).toContain(
      'Expiry date must be',
    )
  })

  it('requires an expiry date before submitting the coupon form', async () => {
    const wrapper = mount(AdminDashboardPage)
    await flushPromises()

    await wrapper.get('[data-test="tab-coupons"]').trigger('click')
    await flushPromises()
    await wrapper.get('[data-test="coupon-code"]').setValue('off10')
    await wrapper.get('[data-test="coupon-percentage"]').setValue('20')
    await wrapper.get('[data-test="create-coupon"]').trigger('click')
    await flushPromises()

    expect(mockedAdmin.createCoupon).not.toHaveBeenCalled()
    expect(wrapper.get('[data-test="admin-error"]').text()).toContain('تاریخ انقضا')
  })

  it('warns when the coupon expiry is in the past and blocks submission', async () => {
    const wrapper = mount(AdminDashboardPage)
    await flushPromises()

    await wrapper.get('[data-test="tab-coupons"]').trigger('click')
    await flushPromises()
    await wrapper.get('[data-test="coupon-code"]').setValue('off10')
    await wrapper.get('[data-test="coupon-percentage"]').setValue('20')
    await wrapper.get('[data-test="coupon-expiry"]').setValue('2020-01-01')
    await wrapper.get('[data-test="create-coupon"]').trigger('click')
    await flushPromises()

    expect(mockedAdmin.createCoupon).not.toHaveBeenCalled()
    expect(wrapper.get('[data-test="admin-error"]').text()).toContain(
      'امروز یا آینده',
    )
  })

  it('limits the expiry picker to today or later', async () => {
    const wrapper = mount(AdminDashboardPage)
    await flushPromises()

    await wrapper.get('[data-test="tab-coupons"]').trigger('click')
    await flushPromises()

    const now = new Date()
    const today = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`
    expect(wrapper.get('[data-test="coupon-expiry"]').attributes('min')).toBe(today)
  })

  it('applies a coupon in the buyer cart and shows the discounted total', async () => {
    mockedCart.applyCoupon.mockResolvedValue({
      original_total: 20000,
      discount_amount: 5000,
      final_total: 15000,
      currency: 'IRR',
      coupon_code: 'SAZAN25',
    })
    const cart = useCartStore()
    cart.add({
      id: 'product-1',
      title: 'قاب گوشی',
      price: '200.00',
      currency: 'IRR',
      quantity: 1,
    })
    const wrapper = mount(CartPage)
    await flushPromises()

    await wrapper.get('[data-test="coupon-input"]').setValue('sazan25')
    await wrapper.get('[data-test="apply-coupon"]').trigger('click')
    await flushPromises()

    expect(mockedCart.applyCoupon).toHaveBeenCalled()
    expect(wrapper.get('[data-test="coupon-success"]').text()).toContain('150')
  })

  it('shows an error for an invalid coupon', async () => {
    mockedCart.applyCoupon.mockRejectedValue({
      response: { data: { error: { code: 'COUPON_NOT_FOUND' } } },
    })
    const cart = useCartStore()
    cart.add({
      id: 'product-2',
      title: 'شارژر',
      price: '100.00',
      currency: 'IRR',
      quantity: 1,
    })
    const wrapper = mount(CartPage)
    await flushPromises()

    await wrapper.get('[data-test="coupon-input"]').setValue('NOPE')
    await wrapper.get('[data-test="apply-coupon"]').trigger('click')
    await flushPromises()

    expect(wrapper.get('[data-test="coupon-error"]').text()).toBeTruthy()
  })
})
