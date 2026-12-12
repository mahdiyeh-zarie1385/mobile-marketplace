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
import ProductFormPage from '../../src/modules/catalog/pages/ProductFormPage.vue'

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

async function fill(wrapper: ReturnType<typeof mount>) {
  await wrapper.get('input[name="title"]').setValue('Phone Case')
  await wrapper.get('textarea[name="description"]').setValue('A sturdy case.')
  await wrapper.get('input[name="price"]').setValue('19.99')
  await wrapper.get('input[name="currency"]').setValue('EUR')
  await wrapper.get('input[name="stock_quantity"]').setValue('10')
  await wrapper.get('input[name="category"]').setValue('cases')
  await wrapper
    .get('input[name="images"]')
    .setValue('https://cdn.example.com/case.jpg')
}

describe('ProductFormPage', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  it('creates a product with a decimal-string price', async () => {
    mockedApi.create.mockResolvedValue(product)
    const wrapper = mount(ProductFormPage, { props: { id: null } })
    await fill(wrapper)

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(mockedApi.create).toHaveBeenCalledWith({
      title: 'Phone Case',
      description: 'A sturdy case.',
      price: '19.99',
      currency: 'EUR',
      stock_quantity: 10,
      category: 'cases',
      images: ['https://cdn.example.com/case.jpg'],
    })
    expect(wrapper.get('[data-test="success"]').text()).toContain('created')
  })

  it('loads an existing product and updates it', async () => {
    mockedApi.get.mockResolvedValue(product)
    mockedApi.update.mockResolvedValue({ ...product, title: 'Updated Case' })
    const wrapper = mount(ProductFormPage, { props: { id: product.id } })
    await flushPromises()
    await wrapper.get('input[name="title"]').setValue('Updated Case')

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(mockedApi.update).toHaveBeenCalled()
    expect(mockedApi.create).not.toHaveBeenCalled()
    expect(wrapper.get('[data-test="success"]').text()).toContain('updated')
  })

  it('rejects invalid price and stock before calling the API', async () => {
    const wrapper = mount(ProductFormPage, { props: { id: null } })
    await fill(wrapper)
    await wrapper.get('input[name="price"]').setValue('10.999')

    await wrapper.get('form').trigger('submit')

    expect(wrapper.get('[data-test="error"]').text()).toContain('2 decimal')
    expect(mockedApi.create).not.toHaveBeenCalled()
  })

  it('maps a forbidden error to a readable message', async () => {
    mockedApi.create.mockRejectedValue({
      response: { data: { error: { code: 'PRODUCT_FORBIDDEN' } } },
    })
    const wrapper = mount(ProductFormPage, { props: { id: null } })
    await fill(wrapper)

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(wrapper.get('[data-test="error"]').text()).toContain('Only sellers')
  })
})
