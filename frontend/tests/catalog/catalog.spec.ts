import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('../../src/modules/catalog/api', () => ({
  catalogApi: {
    list: vi.fn(),
    get: vi.fn(),
  },
}))

import { catalogApi } from '../../src/modules/catalog/api'
import ProductCatalogPage from '../../src/modules/catalog/pages/ProductCatalogPage.vue'
import ProductDetailPage from '../../src/modules/catalog/pages/ProductDetailPage.vue'

const mockedApi = vi.mocked(catalogApi)

// Track mounted catalog wrappers so their debounce timers are cleared on unmount.
const mountedCatalogWrappers: Array<{ unmount: () => void }> = []

function mountCatalog() {
  const wrapper = mount(ProductCatalogPage)
  mountedCatalogWrappers.push(wrapper)
  return wrapper
}

const product = {
  id: '44444444-4444-4444-4444-444444444444',
  title: 'Slim Phone Case',
  description: 'A slim protective case.',
  price: '19.99',
  currency: 'EUR',
  discount_price: null,
  discount_currency: null,
  discount_percent: 0,
  stock_quantity: 10,
  category: 'cases',
  images: ['https://cdn.example.com/case.jpg'],
  shop_name: 'Alice Cases',
  created_at: new Date().toISOString(),
}

const listResponse = {
  items: [product],
  total: 24,
  page: 1,
  page_size: 12,
}

describe('ProductCatalogPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockedApi.list.mockResolvedValue(listResponse)
  })

  afterEach(() => {
    mountedCatalogWrappers.forEach((wrapper) => wrapper.unmount())
    mountedCatalogWrappers.length = 0
  })

  it('renders a grid of products with price and shop name', async () => {
    const wrapper = mountCatalog()
    await flushPromises()

    const card = wrapper.get('[data-test="product-card"]')
    expect(card.text()).toContain('Slim Phone Case')
    expect(card.text()).toContain('19.99')
    expect(card.text()).toContain('EUR')
    expect(card.text()).toContain('Alice Cases')
    expect(card.get('[data-test="detail-link"]').attributes('to')).toContain(product.id)
  })

  it('applies search, filters and pagination through the API', async () => {
    const wrapper = mountCatalog()
    await flushPromises()
    await wrapper.get('input[name="q"]').setValue('case')
    await wrapper.get('input[name="category"]').setValue('cases')
    await wrapper.get('input[name="min_price"]').setValue('10.00')
    await wrapper.get('input[name="max_price"]').setValue('25.00')
    await wrapper.get('select[name="currency"]').setValue('EUR')

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(mockedApi.list).toHaveBeenLastCalledWith({
      q: 'case',
      category: 'cases',
      min_price: '10.00',
      max_price: '25.00',
      currency: 'EUR',
      min_discount_percent: null,
      page: 1,
      page_size: 12,
    })
  })

  it('moves to the next page', async () => {
    const wrapper = mountCatalog()
    await flushPromises()

    await wrapper.get('[data-test="next-page"]').trigger('click')
    await flushPromises()

    expect(mockedApi.list).toHaveBeenLastCalledWith(
      expect.objectContaining({ page: 2 }),
    )
  })

  it('shows an empty state and clears filters', async () => {
    mockedApi.list.mockResolvedValue({ items: [], total: 0, page: 1, page_size: 12 })
    const wrapper = mountCatalog()
    await flushPromises()

    expect(wrapper.get('[data-test="empty"]').text()).toContain('No products')

    await wrapper.get('[data-test="clear"]').trigger('click')
    await flushPromises()

    expect((wrapper.get('input[name="q"]').element as HTMLInputElement).value).toBe('')
    expect(mockedApi.list).toHaveBeenLastCalledWith(
      expect.objectContaining({ q: '' }),
    )
  })

  it('shows skeleton cards while the catalog is loading', async () => {
    mockedApi.list.mockReturnValue(new Promise(() => {}))
    const wrapper = mountCatalog()
    await flushPromises()

    expect(wrapper.findAll('[data-test="skeleton-card"]').length).toBeGreaterThan(0)
    expect(wrapper.find('[data-test="product-card"]').exists()).toBe(false)
  })

  it('applies the discount filter', async () => {
    const wrapper = mountCatalog()
    await flushPromises()

    await wrapper.get('[data-test="discount-filter"]').setValue('20')
    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(mockedApi.list).toHaveBeenCalledWith(
      expect.objectContaining({ min_discount_percent: 20 }),
    )
  })

  it('loads more results without replacing existing cards', async () => {
    const secondPage = { ...product, id: 'another-product', title: 'شارژر' }
    mockedApi.list
      .mockResolvedValueOnce({ ...listResponse, items: [product] } as never)
      .mockResolvedValueOnce({ ...listResponse, items: [secondPage], page: 2 } as never)
    const wrapper = mountCatalog()
    await flushPromises()

    await wrapper.get('[data-test="load-more"]').trigger('click')
    await flushPromises()

    expect(wrapper.findAll('[data-test="product-card"]')).toHaveLength(2)
    expect(wrapper.text()).toContain('شارژر')
  })

  it('shows a retryable error state', async () => {
    mockedApi.list.mockRejectedValueOnce({
      response: { data: { error: { code: 'PRODUCT_ERROR' } } },
    })
    const wrapper = mountCatalog()
    await flushPromises()

    expect(wrapper.get('[data-test="error"]').text()).toContain('Unable to save')
    expect(wrapper.find('[data-test="retry"]').exists()).toBe(true)
  })
})

describe('ProductDetailPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders a public product detail', async () => {
    mockedApi.get.mockResolvedValue(product)
    const wrapper = mount(ProductDetailPage, { props: { id: product.id } })
    await flushPromises()

    expect(wrapper.text()).toContain('Slim Phone Case')
    expect(wrapper.text()).toContain('Alice Cases')
    expect(wrapper.text()).toContain('19.99')
  })

  it('shows the product-detail skeleton while a product is loading', async () => {
    mockedApi.get.mockReturnValue(new Promise(() => {}))
    const wrapper = mount(ProductDetailPage, { props: { id: 'loading-product' } })
    await flushPromises()

    expect(wrapper.findAll('[data-test="detail-skeleton"]').length).toBe(1)
    expect(wrapper.findAll('.sk-block').length).toBeGreaterThan(5)
  })

  it('shows not found for a missing product', async () => {
    mockedApi.get.mockRejectedValue({
      response: { data: { error: { code: 'PRODUCT_NOT_FOUND' } } },
    })
    const wrapper = mount(ProductDetailPage, { props: { id: product.id } })
    await flushPromises()

    expect(wrapper.get('[data-test="error"]').text()).toContain('not found')
  })
})
