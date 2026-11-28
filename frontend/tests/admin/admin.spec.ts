import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('../../src/modules/admin/api', () => ({
  adminApi: {
    listUsers: vi.fn(),
    listSellers: vi.fn(),
    listProducts: vi.fn(),
    approveSeller: vi.fn(),
    rejectSeller: vi.fn(),
  },
}))

import { adminApi } from '../../src/modules/admin/api'
import AdminDashboardPage from '../../src/modules/admin/pages/AdminDashboardPage.vue'

const mockedApi = vi.mocked(adminApi)

const emptyPage = { items: [], total: 0, page: 1, page_size: 20 }
const seller = {
  id: 'seller-1',
  user_id: 'user-1',
  name: 'علی',
  shop_name: 'فروشگاه علی',
  slug: 'ali-shop',
  bio: '',
  contact_info: { email: 'ali@example.com' },
  status: 'pending',
  created_at: new Date().toISOString(),
}
const user = {
  id: 'user-1',
  email: 'buyer@example.com',
  roles: ['buyer'],
  status: 'active',
  email_verified: false,
  created_at: new Date().toISOString(),
}
const product = {
  id: 'product-1',
  seller_profile_id: 'seller-1',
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
}

describe('AdminDashboardPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockedApi.listUsers.mockResolvedValue({ ...emptyPage, items: [user], total: 1 } as never)
    mockedApi.listSellers.mockResolvedValue({ ...emptyPage, items: [seller], total: 1 } as never)
    mockedApi.listProducts.mockResolvedValue({ ...emptyPage, items: [product], total: 1 } as never)
  })

  it('renders the four sidebar sections and loads the default panel', async () => {
    const wrapper = mount(AdminDashboardPage)
    await flushPromises()

    for (const label of ['کاربران', 'فروشندگان', 'محصولات', 'سفارشات']) {
      expect(wrapper.text()).toContain(label)
    }
    expect(mockedApi.listUsers).toHaveBeenCalled()
    expect(wrapper.text()).toContain('buyer@example.com')
  })

  it('shows sellers and approves a pending seller', async () => {
    mockedApi.approveSeller.mockResolvedValue({ ...seller, status: 'published' } as never)
    const wrapper = mount(AdminDashboardPage)
    await flushPromises()

    await wrapper.get('[data-test="tab-sellers"]').trigger('click')
    await flushPromises()

    expect(mockedApi.listSellers).toHaveBeenCalled()
    expect(wrapper.text()).toContain('فروشگاه علی')

    await wrapper.get('[data-test="approve-seller"]').trigger('click')
    await flushPromises()

    expect(mockedApi.approveSeller).toHaveBeenCalledWith(seller.id)
  })

  it('rejects a seller with a reason', async () => {
    mockedApi.rejectSeller.mockResolvedValue({ ...seller, status: 'rejected' } as never)
    const wrapper = mount(AdminDashboardPage)
    await flushPromises()
    await wrapper.get('[data-test="tab-sellers"]').trigger('click')
    await flushPromises()

    await wrapper.get('[data-test="reject-reason"]').setValue('ناقص')
    await wrapper.get('[data-test="reject-seller"]').trigger('click')
    await flushPromises()

    expect(mockedApi.rejectSeller).toHaveBeenCalledWith(seller.id, 'ناقص')
  })

  it('shows the orders placeholder', async () => {
    const wrapper = mount(AdminDashboardPage)
    await flushPromises()

    await wrapper.get('[data-test="tab-orders"]').trigger('click')

    expect(wrapper.get('[data-test="orders-placeholder"]').text()).toContain('به زودی')
  })
})
