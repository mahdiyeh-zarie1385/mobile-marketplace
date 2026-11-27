import { mount, flushPromises } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { pushMock } = vi.hoisted(() => ({ pushMock: vi.fn() }))

vi.mock('vue-router', async () => {
  const actual = await vi.importActual<typeof import('vue-router')>('vue-router')
  return { ...actual, useRouter: () => ({ push: pushMock }) }
})

vi.mock('../../src/modules/sellers/api', () => ({
  sellerApi: { getMine: vi.fn().mockResolvedValue({ shop_name: 'فروشگاه تست' }) },
}))

vi.mock('../../src/modules/auth/api', () => ({
  authApi: {
    login: vi.fn(),
    register: vi.fn(),
    me: vi.fn(),
  },
}))

import { authApi } from '../../src/modules/auth/api'
import LoginPage from '../../src/modules/auth/pages/LoginPage.vue'
import { useAuthStore } from '../../src/stores/auth'

const mockedApi = vi.mocked(authApi)

const loginResponse = {
  access_token: 'jwt-token-value',
  token_type: 'bearer',
  expires_in: 900,
  user: {
    id: '11111111-1111-1111-1111-111111111111',
    email: 'buyer@example.com',
    roles: ['buyer'],
    email_verified: false,
    status: 'active',
    created_at: new Date().toISOString(),
  },
}

describe('LoginPage', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
    pushMock.mockClear()
  })

  it('renders email and password fields with accessible labels', () => {
    const wrapper = mount(LoginPage)

    expect(wrapper.get('label[for="email"]').text()).toContain('ایمیل')
    expect(wrapper.get('label[for="password"]').text()).toContain('رمز عبور')
    expect(wrapper.get('input[name="email"]').attributes('type')).toBe('email')
    expect(wrapper.get('input[name="password"]').attributes('type')).toBe('password')
  })

  it('shows a validation error without calling the API when email is empty', async () => {
    const wrapper = mount(LoginPage)
    await wrapper.get('input[name="password"]').setValue('valid-password')
    await wrapper.get('form').trigger('submit')

    expect(wrapper.get('[data-test="error"]').text()).toContain('ایمیل الزامی است')
    expect(mockedApi.login).not.toHaveBeenCalled()
  })

  it('calls login with the entered credentials', async () => {
    mockedApi.login.mockResolvedValue(loginResponse)
    mockedApi.me.mockResolvedValue(loginResponse.user)
    const wrapper = mount(LoginPage)
    await wrapper.get('input[name="email"]').setValue('Buyer@Example.com')
    await wrapper.get('input[name="password"]').setValue('valid-password')

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(mockedApi.login).toHaveBeenCalledWith({
      email: 'Buyer@Example.com',
      password: 'valid-password',
    })
  })

  it('shows a generic error for invalid credentials', async () => {
    mockedApi.login.mockRejectedValue({
      response: { data: { error: { code: 'AUTH_INVALID_CREDENTIALS' } } },
    })
    const wrapper = mount(LoginPage)
    await wrapper.get('input[name="email"]').setValue('buyer@example.com')
    await wrapper.get('input[name="password"]').setValue('wrong-password')

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(wrapper.get('[data-test="error"]').text()).toBe('ایمیل یا رمز عبور اشتباه است.')
  })

  it('keeps the token in memory only after a successful login', async () => {
    mockedApi.login.mockResolvedValue(loginResponse)
    mockedApi.me.mockResolvedValue(loginResponse.user)
    const wrapper = mount(LoginPage)
    const store = useAuthStore()
    await wrapper.get('input[name="email"]').setValue('buyer@example.com')
    await wrapper.get('input[name="password"]').setValue('valid-password')

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    const storage = (globalThis as { localStorage?: Storage }).localStorage
    expect(store.token).toBe('jwt-token-value')
    expect(storage?.getItem('token') ?? null).toBeNull()
    expect(mockedApi.me).toHaveBeenCalledWith('jwt-token-value')
    expect(wrapper.get('[data-test="success"]').text()).toContain('وارد شدید')
    expect(pushMock).toHaveBeenCalledWith('/dashboard')
  })

  it('redirects a seller to the seller dashboard', async () => {
    mockedApi.login.mockResolvedValue(loginResponse)
    mockedApi.me.mockResolvedValue({ ...loginResponse.user, roles: ['seller'] })
    const wrapper = mount(LoginPage)
    await wrapper.get('input[name="email"]').setValue('seller@example.com')
    await wrapper.get('input[name="password"]').setValue('valid-password')

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(pushMock).toHaveBeenCalledWith('/seller/dashboard')
  })
})
