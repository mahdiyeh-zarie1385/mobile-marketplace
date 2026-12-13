import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const { pushMock } = vi.hoisted(() => ({ pushMock: vi.fn() }))

vi.mock('vue-router', async () => {
  const actual = await vi.importActual<typeof import('vue-router')>('vue-router')
  return { ...actual, useRouter: () => ({ push: pushMock }) }
})

import AppNavbar from '../../src/components/layout/AppNavbar.vue'
import { useAuthStore } from '../../src/stores/auth'
import { useThemeStore } from '../../src/stores/theme'

describe('AppNavbar', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
    pushMock.mockClear()
  })

  it('shows login and register links when logged out', () => {
    const wrapper = mount(AppNavbar)

    expect(wrapper.text()).toContain('ورود')
    expect(wrapper.text()).toContain('ثبت نام')
    expect(wrapper.find('[data-test="logout"]').exists()).toBe(false)
  })

  it('toggles dark mode from the navbar', async () => {
    const theme = useThemeStore()
    const wrapper = mount(AppNavbar)

    await wrapper.get('[data-test="theme-toggle"]').trigger('click')

    expect(theme.isDark).toBe(true)
    expect(document.documentElement.classList.contains('dark')).toBe(true)
  })

  it('shows the admin menu only to admins', () => {
    const store = useAuthStore()
    store.token = 'jwt-token'
    store.user = {
      id: '1',
      email: 'buyer@example.com',
      roles: ['buyer'],
      email_verified: false,
      status: 'active',
      created_at: new Date().toISOString(),
    }

    expect(mount(AppNavbar).find('[data-test="admin-link"]').exists()).toBe(false)

    store.user.roles = ['buyer', 'admin']
    const adminNav = mount(AppNavbar)
    expect(adminNav.get('[data-test="admin-link"]').attributes('to')).toBe('/admin')
  })

  it('shows the user name and a logout button when logged in', async () => {
    const store = useAuthStore()
    store.token = 'jwt-token'
    store.displayName = 'فروشگاه علی'

    const wrapper = mount(AppNavbar)
    await flushPromises()

    expect(wrapper.text()).toContain('فروشگاه علی')
    const logout = wrapper.get('[data-test="logout"]')
    await logout.trigger('click')

    expect(store.token).toBeNull()
    expect(pushMock).toHaveBeenCalledWith('/login')
  })
})
