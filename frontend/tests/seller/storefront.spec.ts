import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('../../src/modules/sellers/api', () => ({
  sellerApi: {
    create: vi.fn(),
    getMine: vi.fn(),
    update: vi.fn(),
    getBySlug: vi.fn(),
  },
}))

import { sellerApi } from '../../src/modules/sellers/api'
import SellerStorefrontPage from '../../src/modules/sellers/pages/SellerStorefrontPage.vue'

const mockedApi = vi.mocked(sellerApi)

const profile = {
  id: '22222222-2222-2222-2222-222222222222',
  name: 'Alice',
  shop_name: 'Alice Cases',
  slug: 'alice-cases',
  bio: 'Cases for every phone.',
  contact_info: { email: 'alice@example.com', phone: '+353870000000' },
  created_at: new Date().toISOString(),
}

describe('SellerStorefrontPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('loads and renders seller information with a products placeholder', async () => {
    mockedApi.getBySlug.mockResolvedValue(profile)
    const wrapper = mount(SellerStorefrontPage, { props: { slug: 'alice-cases' } })
    await flushPromises()

    expect(mockedApi.getBySlug).toHaveBeenCalledWith('alice-cases')
    expect(wrapper.text()).toContain('Alice Cases')
    expect(wrapper.text()).toContain('Alice')
    expect(wrapper.text()).toContain('Cases for every phone.')
    expect(wrapper.text()).toContain('alice@example.com')
    expect(wrapper.text()).toContain('+353870000000')
    expect(wrapper.get('[data-test="products-placeholder"]').text()).toContain(
      'Products coming soon',
    )
  })

  it('shows a clear error state for an unknown seller', async () => {
    mockedApi.getBySlug.mockRejectedValue({
      response: { data: { error: { code: 'SELLER_PROFILE_NOT_FOUND' } } },
    })
    const wrapper = mount(SellerStorefrontPage, { props: { slug: 'nobody' } })
    await flushPromises()

    expect(wrapper.get('[data-test="error"]').text()).toContain('Seller not found')
    expect(wrapper.find('[data-test="products-placeholder"]').exists()).toBe(false)
  })
})
