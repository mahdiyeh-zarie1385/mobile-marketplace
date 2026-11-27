import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.mock('vue-router', async () => {
  const actual = await vi.importActual<typeof import('vue-router')>('vue-router')
  return { ...actual, useRouter: () => ({ push: vi.fn() }) }
})

vi.mock('../../src/modules/auth/api', () => ({
  authApi: {
    login: vi.fn(),
    register: vi.fn(),
    me: vi.fn(),
  },
}))

import LoginPage from '../../src/modules/auth/pages/LoginPage.vue'
import RegisterPage from '../../src/modules/auth/pages/RegisterPage.vue'

describe('Auth layout', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it.each([
    ['login', LoginPage],
    ['register', RegisterPage],
  ])('%s page renders modern nav, hero and form card', (_name, Page) => {
    const wrapper = mount(Page)

    const nav = wrapper.get('[data-test="top-nav"]')
    expect(nav.text()).toContain('مارکتپلیس لوازم جانبی موبایل')
    expect(wrapper.find('[data-test="brand-mark"]').exists()).toBe(true)

    expect(wrapper.get('[data-test="hero"]').text()).toContain('همه چیز برای دستگاه‌های شما')
    expect(wrapper.find('[data-test="auth-card"]').exists()).toBe(true)

    expect(wrapper.get('input[name="email"]').classes()).toContain('auth-input')
    expect(wrapper.get('button[type="submit"]').classes()).toContain('btn-primary')
  })
})
