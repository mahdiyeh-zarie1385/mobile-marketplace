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
import SellerProfileEditPage from '../../src/modules/sellers/pages/SellerProfileEditPage.vue'

const mockedApi = vi.mocked(sellerApi)

const profile = {
  id: '22222222-2222-2222-2222-222222222222',
  user_id: '11111111-1111-1111-1111-111111111111',
  name: 'Alice',
  shop_name: 'Alice Cases',
  slug: 'alice-cases',
  bio: 'Cases for every phone.',
  contact_info: { email: 'alice@example.com' },
  status: 'published',
  created_at: new Date().toISOString(),
  updated_at: new Date().toISOString(),
}

async function mountPage() {
  const wrapper = mount(SellerProfileEditPage)
  await flushPromises()
  return wrapper
}

async function fillValidForm(wrapper: ReturnType<typeof mount>) {
  await wrapper.get('input[name="name"]').setValue('Alice')
  await wrapper.get('input[name="shop_name"]').setValue('Alice Cases')
  await wrapper.get('textarea[name="bio"]').setValue('Cases for every phone.')
  await wrapper.get('input[name="email"]').setValue('alice@example.com')
}

describe('SellerProfileEditPage', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockedApi.getMine.mockRejectedValue({ response: { status: 404 } })
  })

  it('renders all profile fields with labels', async () => {
    const wrapper = await mountPage()

    expect(wrapper.find('label[for="name"]').exists()).toBe(true)
    expect(wrapper.find('input[name="shop_name"]').exists()).toBe(true)
    expect(wrapper.find('textarea[name="bio"]').exists()).toBe(true)
    expect(wrapper.find('input[name="email"]').exists()).toBe(true)
    expect(wrapper.find('input[name="phone"]').exists()).toBe(true)
    expect(wrapper.find('input[name="website"]').exists()).toBe(true)
  })

  it('validates name and contact info before calling the API', async () => {
    const wrapper = await mountPage()
    await wrapper.get('input[name="shop_name"]').setValue('Alice Cases')

    await wrapper.get('form').trigger('submit')

    expect(wrapper.get('[data-test="error"]').text()).toContain('Name')
    expect(mockedApi.create).not.toHaveBeenCalled()
  })

  it('creates a profile and shows the public storefront link', async () => {
    mockedApi.create.mockResolvedValue(profile)
    const wrapper = await mountPage()
    await fillValidForm(wrapper)

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(mockedApi.create).toHaveBeenCalledWith({
      name: 'Alice',
      shop_name: 'Alice Cases',
      bio: 'Cases for every phone.',
      contact_info: { email: 'alice@example.com' },
    })
    expect(wrapper.get('[data-test="success"]').text()).toContain('Profile created')
    expect(wrapper.get('[data-test="storefront-link"]').attributes('to')).toContain(
      '/sellers/alice-cases',
    )
  })

  it('maps duplicate profile errors to a readable message', async () => {
    mockedApi.create.mockRejectedValue({
      response: { data: { error: { code: 'SELLER_PROFILE_ALREADY_EXISTS' } } },
    })
    const wrapper = await mountPage()
    await fillValidForm(wrapper)

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(wrapper.get('[data-test="error"]').text()).toContain('already exists')
  })

  it('updates an existing profile instead of creating a second one', async () => {
    mockedApi.getMine.mockResolvedValue(profile)
    mockedApi.update.mockResolvedValue({ ...profile, name: 'Alice Updated' })
    const wrapper = await mountPage()
    await fillValidForm(wrapper)

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(mockedApi.update).toHaveBeenCalled()
    expect(mockedApi.create).not.toHaveBeenCalled()
    expect(wrapper.get('[data-test="success"]').text()).toContain('Profile updated')
  })
})
