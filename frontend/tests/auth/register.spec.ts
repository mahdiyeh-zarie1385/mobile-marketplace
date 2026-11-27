import { mount, flushPromises } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { pushMock } = vi.hoisted(() => ({ pushMock: vi.fn() }))

vi.mock('vue-router', async () => {
  const actual = await vi.importActual<typeof import('vue-router')>('vue-router')
  return { ...actual, useRouter: () => ({ push: pushMock }) }
})

vi.mock('../../src/modules/auth/api', () => ({
  authApi: {
    login: vi.fn(),
    register: vi.fn(),
    me: vi.fn(),
  },
}))

import { authApi } from '../../src/modules/auth/api'
import RegisterPage from '../../src/modules/auth/pages/RegisterPage.vue'
import { useAuthStore } from '../../src/stores/auth'

const mockedApi = vi.mocked(authApi)

const registeredUser = {
  id: '11111111-1111-1111-1111-111111111111',
  email: 'buyer@example.com',
  roles: ['buyer'],
  email_verified: false,
  status: 'active',
  created_at: new Date().toISOString(),
}

describe('RegisterPage', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
    pushMock.mockClear()
  })

  it('renders email, password, and confirmation fields', () => {
    const wrapper = mount(RegisterPage)

    expect(wrapper.find('input[name="email"]').exists()).toBe(true)
    expect(wrapper.find('input[name="password"]').exists()).toBe(true)
    expect(wrapper.find('input[name="confirmPassword"]').exists()).toBe(true)
  })

  it('rejects a password shorter than eight characters without calling the API', async () => {
    const wrapper = mount(RegisterPage)
    await wrapper.get('input[name="email"]').setValue('buyer@example.com')
    await wrapper.get('input[name="password"]').setValue('short')
    await wrapper.get('input[name="confirmPassword"]').setValue('short')

    await wrapper.get('form').trigger('submit')

    expect(wrapper.get('[data-test="error"]').text()).toContain('۸ کاراکتر')
    expect(mockedApi.register).not.toHaveBeenCalled()
  })

  it('rejects mismatched password confirmation', async () => {
    const wrapper = mount(RegisterPage)
    await wrapper.get('input[name="email"]').setValue('buyer@example.com')
    await wrapper.get('input[name="password"]').setValue('valid-password')
    await wrapper.get('input[name="confirmPassword"]').setValue('different-password')

    await wrapper.get('form').trigger('submit')

    expect(wrapper.get('[data-test="error"]').text()).toContain('یکسان نیستند')
    expect(mockedApi.register).not.toHaveBeenCalled()
  })

  it('registers, logs in, and redirects to the customer dashboard', async () => {
    mockedApi.register.mockResolvedValue(registeredUser)
    mockedApi.login.mockResolvedValue({
      access_token: 'jwt-token-value',
      token_type: 'bearer',
      expires_in: 900,
      user: registeredUser,
    })
    mockedApi.me.mockResolvedValue(registeredUser)
    const wrapper = mount(RegisterPage)
    const store = useAuthStore()
    await wrapper.get('input[name="email"]').setValue('  Buyer@Example.com ')
    await wrapper.get('input[name="password"]').setValue('valid-password')
    await wrapper.get('input[name="confirmPassword"]').setValue('valid-password')

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(mockedApi.register).toHaveBeenCalledWith({
      email: 'Buyer@Example.com',
      password: 'valid-password',
    })
    expect(store.token).toBe('jwt-token-value')
    expect(wrapper.get('[data-test="success"]').text()).toContain('حساب شما ایجاد شد')
    expect(pushMock).toHaveBeenCalledWith('/dashboard')
  })

  it('maps a duplicate-email error to a readable message', async () => {
    mockedApi.register.mockRejectedValue({
      response: { data: { error: { code: 'AUTH_EMAIL_ALREADY_EXISTS' } } },
    })
    const wrapper = mount(RegisterPage)
    await wrapper.get('input[name="email"]').setValue('buyer@example.com')
    await wrapper.get('input[name="password"]').setValue('valid-password')
    await wrapper.get('input[name="confirmPassword"]').setValue('valid-password')

    await wrapper.get('form').trigger('submit')
    await flushPromises()

    expect(wrapper.get('[data-test="error"]').text()).toContain('از قبل وجود دارد')
  })
})
