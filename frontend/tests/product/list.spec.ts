import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('../../src/modules/catalog/api', () => ({
  productApi: {
    list: vi.fn(),
    get: vi.fn(),
    create: vi.fn(),
    update: vi.fn(),
    archive: vi.fn(),
  },
}))

import { productApi } from '../../src/modules/catalog/api'
import ProductListPage from '../../src/modules/catalog/pages/ProductListPage.vue'

const mockedApi = vi.mocked(productApi)

const product = {
  id: '33333333-3333-3333-3333-333333333333',
  seller_profile_id: '22222222-2222-2222-2222-222222222222',
  title: 'Phone Case',
  description: 'A sturdy case.',
  price: '19.99',
  price_minor_units: 1999,
  currency: 'EUR',
  discount_price: null,
  discount_currency: null,
  discount_percent: 0,
  stock_quantity: 10,
  category: 'cases',
  images: ['https://cdn.example.com/case.jpg'],
  status: 'active',
  created_at: new Date().toISOString(),
  updated_at: new Date().toISOString(),
}

describe('ProductListPage', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  it('shows an empty state when the seller has no products', async () => {
    mockedApi.list.mockResolvedValue({ items: [], total: 0, page: 1, page_size: 100 })
    const wrapper = mount(ProductListPage)
    await flushPromises()

    expect(wrapper.get('[data-test="empty"]').text()).toContain('No products yet')
    expect(wrapper.find('[data-test="product-row"]').exists()).toBe(false)
  })

  it('renders own products with price, currency, stock and category', async () => {
    mockedApi.list.mockResolvedValue({ items: [product], total: 1, page: 1, page_size: 100 })
    const wrapper = mount(ProductListPage)
    await flushPromises()

    const row = wrapper.get('[data-test="product-row"]')
    expect(row.text()).toContain('Phone Case')
    expect(row.text()).toContain('19.99')
    expect(row.text()).toContain('EUR')
    expect(row.text()).toContain('10')
    expect(row.text()).toContain('cases')
  })

  it('requires confirmation before archiving a product', async () => {
    mockedApi.list.mockResolvedValue({ items: [product], total: 1, page: 1, page_size: 100 })
    mockedApi.archive.mockResolvedValue(undefined)
    const wrapper = mount(ProductListPage)
    await flushPromises()

    await wrapper.get('[data-test="delete"]').trigger('click')
    expect(mockedApi.archive).not.toHaveBeenCalled()
    expect(wrapper.find('[data-test="confirm-delete"]').exists()).toBe(true)

    await wrapper.get('[data-test="confirm-delete"]').trigger('click')
    await flushPromises()

    expect(mockedApi.archive).toHaveBeenCalledWith(product.id)
    expect(wrapper.find('[data-test="product-row"]').exists()).toBe(false)
  })

  it('shows a readable error when listing fails', async () => {
    mockedApi.list.mockRejectedValue({
      response: { data: { error: { code: 'PRODUCT_FORBIDDEN' } } },
    })
    const wrapper = mount(ProductListPage)
    await flushPromises()

    expect(wrapper.get('[data-test="error"]').text()).toContain('Only sellers')
  })
})
