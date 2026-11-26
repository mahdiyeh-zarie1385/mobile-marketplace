import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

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

const product = {
  id: '44444444-4444-4444-4444-444444444444',
  title: 'Slim Phone Case',
  description: 'A slim protective case.',
  price: '19.99',
  currency: 'EUR',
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

  it('renders a grid of products with price and shop name', async () => {
    const wrapper = mount(ProductCatalogPage)
    await flushPromises()

    const card = wrapper.get('[data-test="product-card"]')
    expect(card.text()).toContain('Slim Phone Case')
    expect(card.text()).toContain('19.99')
    expect(card.text()).toContain('EUR')
    expect(card.text()).toContain('Alice Cases')
    expect(card.get('[data-test="detail-link"]').attributes('to')).toContain(product.id)
  })

  it('applies search, filters and pagination through the API', async () => {
    const wrapper = mount(ProductCatalogPage)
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
      page: 1,
      page_size: 12,
    })
  })

  it('moves to the next page', async () => {
    const wrapper = mount(ProductCatalogPage)
    await flushPromises()

    await wrapper.get('[data-test="next-page"]').trigger('click')
    await flushPromises()

    expect(mockedApi.list).toHaveBeenLastCalledWith(
      expect.objectContaining({ page: 2 }),
    )
  })

  it('shows an empty state and clears filters', async () => {
    mockedApi.list.mockResolvedValue({ items: [], total: 0, page: 1, page_size: 12 })
    const wrapper = mount(ProductCatalogPage)
    await flushPromises()

    expect(wrapper.get('[data-test="empty"]').text()).toContain('No products')

    await wrapper.get('[data-test="clear"]').trigger('click')
    await flushPromises()

    expect((wrapper.get('input[name="q"]').element as HTMLInputElement).value).toBe('')
    expect(mockedApi.list).toHaveBeenLastCalledWith(
      expect.objectContaining({ q: '' }),
    )
  })

  it('shows a retryable error state', async () => {
    mockedApi.list.mockRejectedValueOnce({
      response: { data: { error: { code: 'PRODUCT_ERROR' } } },
    })
    const wrapper = mount(ProductCatalogPage)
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

  it('shows not found for a missing product', async () => {
    mockedApi.get.mockRejectedValue({
      response: { data: { error: { code: 'PRODUCT_NOT_FOUND' } } },
    })
    const wrapper = mount(ProductDetailPage, { props: { id: product.id } })
    await flushPromises()

    expect(wrapper.get('[data-test="error"]').text()).toContain('not found')
  })
})
