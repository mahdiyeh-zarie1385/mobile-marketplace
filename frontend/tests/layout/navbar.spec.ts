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
