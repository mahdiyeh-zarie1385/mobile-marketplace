import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('../../src/modules/sellers/api', () => ({
  sellerApi: { getMine: vi.fn() },
}))
vi.mock('../../src/modules/catalog/api', () => ({
  productApi: { list: vi.fn() },
}))

import { productApi } from '../../src/modules/catalog/api'
import DashboardPage from '../../src/modules/dashboard/pages/DashboardPage.vue'
import SellerDashboardPage from '../../src/modules/dashboard/pages/SellerDashboardPage.vue'
import { sellerApi } from '../../src/modules/sellers/api'
import { useAuthStore } from '../../src/stores/auth'

describe('DashboardPage', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  it('welcomes a buyer and links to the product catalog', () => {
    const store = useAuthStore()
    store.user = {
      id: '1',
      email: 'buyer@example.com',
      roles: ['buyer'],
      email_verified: false,
      status: 'active',
      created_at: new Date().toISOString(),
    }

    const wrapper = mount(DashboardPage)

    expect(wrapper.text()).toContain('buyer@example.com')
    expect(wrapper.get('[data-test="catalog-link"]').attributes('to')).toBe('/products')
  })

  it('shows SRS-aligned buyer stats and quick actions', () => {
    const store = useAuthStore()
    store.user = {
      id: '1',
      email: 'buyer@example.com',
      roles: ['buyer'],
      email_verified: false,
      status: 'active',
      created_at: new Date().toISOString(),
    }

    const wrapper = mount(DashboardPage)

    expect(wrapper.findAll('[data-test="buyer-stat"]').length).toBeGreaterThanOrEqual(4)
    expect(wrapper.text()).toContain('سفارشات فعال')
    expect(wrapper.text()).toContain('آیتم‌های سبد خرید')
    expect(wrapper.text()).toContain('محصولات مقایسه شده')
    expect(wrapper.find('[data-test="compare-link"]').exists()).toBe(true)
    expect(wrapper.find('[data-test="orders-link"]').exists()).toBe(true)
  })
})

describe('SellerDashboardPage', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  it('shows the seller profile and their products', async () => {
    vi.mocked(sellerApi.getMine).mockResolvedValue({
      id: 'profile-1',
      user_id: 'user-1',
      name: 'علی',
      shop_name: 'فروشگاه علی',
      slug: 'ali-shop',
      bio: 'لوازم جانبی با کیفیت',
      contact_info: { email: 'ali@example.com' },
      status: 'published',
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    } as never)
    vi.mocked(productApi.list).mockResolvedValue({
      items: [
        {
          id: 'product-1',
          seller_profile_id: 'profile-1',
          title: 'قاب گوشی',
          description: '',
          price: '19.99',
          price_minor_units: 1999,
          currency: 'EUR',
          stock_quantity: 5,
          category: 'cases',
          images: [],
          status: 'active',
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
        },
      ],
      total: 1,
      page: 1,
      page_size: 100,
    } as never)

    const wrapper = mount(SellerDashboardPage)
    await flushPromises()

    expect(wrapper.text()).toContain('فروشگاه علی')
    expect(wrapper.text()).toContain('قاب گوشی')
    expect(wrapper.get('[data-test="products-link"]').attributes('to')).toBe(
      '/seller/products',
    )
  })

  it('shows skeleton cards while the seller dashboard loads', async () => {
    vi.mocked(sellerApi.getMine).mockReturnValue(new Promise(() => {}))
    vi.mocked(productApi.list).mockReturnValue(new Promise(() => {}))

    const wrapper = mount(SellerDashboardPage)
    await flushPromises()

    expect(wrapper.findAll('[data-test="skeleton-card"]').length).toBeGreaterThan(0)
  })

  it('shows SRS-aligned seller summary and fulfillment panel', async () => {
    vi.mocked(sellerApi.getMine).mockResolvedValue({
      id: 'profile-1',
      user_id: 'user-1',
      name: 'علی',
      shop_name: 'فروشگاه علی',
      slug: 'ali-shop',
      bio: '',
      contact_info: { email: 'ali@example.com' },
      status: 'published',
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    } as never)
    vi.mocked(productApi.list).mockResolvedValue({
      items: [
        {
          id: 'product-1',
          seller_profile_id: 'profile-1',
          title: 'قاب گوشی',
          description: '',
          price: '19.99',
          price_minor_units: 1999,
          currency: 'EUR',
          stock_quantity: 3,
          category: 'cases',
          images: [],
          status: 'active',
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
        },
      ],
      total: 1,
      page: 1,
      page_size: 100,
    } as never)

    const wrapper = mount(SellerDashboardPage)
    await flushPromises()

    expect(wrapper.findAll('[data-test="seller-stat"]').length).toBeGreaterThanOrEqual(4)
    expect(wrapper.text()).toContain('محصولات فعال')
    expect(wrapper.text()).toContain('موجودی کم')
    expect(wrapper.get('[data-test="fulfillment-panel"]').text()).toContain('آمادهسازی')
  })
})
