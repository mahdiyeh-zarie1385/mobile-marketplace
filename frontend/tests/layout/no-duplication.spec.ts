import { flushPromises, mount } from '@vue/test-utils'
import type { Component } from 'vue'
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { beforeEach, describe, expect, it } from 'vitest'

import App from '../../src/App.vue'
import LoginPage from '../../src/modules/auth/pages/LoginPage.vue'
import RegisterPage from '../../src/modules/auth/pages/RegisterPage.vue'

async function mountRoute(path: string, component: Component) {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [{ path, component }],
  })
  router.push(path)
  await router.isReady()

  const wrapper = mount(App, {
    global: { plugins: [createPinia(), router] },
  })
  await flushPromises()
  return wrapper
}

describe('App shell layout', () => {
  beforeEach(() => {
    document.body.innerHTML = ''
  })

  it('renders the navbar, login form and hero exactly once on /login', async () => {
    const wrapper = await mountRoute('/login', LoginPage)

    expect(wrapper.findAll('[data-test="top-nav"]')).toHaveLength(1)
    expect(wrapper.findAll('form')).toHaveLength(1)
    expect(wrapper.findAll('input[name="email"]')).toHaveLength(1)
    expect(wrapper.findAll('[data-test="hero"]')).toHaveLength(1)
  })

  it('renders the navbar and register form exactly once on /register', async () => {
    const wrapper = await mountRoute('/register', RegisterPage)

    expect(wrapper.findAll('[data-test="top-nav"]')).toHaveLength(1)
    expect(wrapper.findAll('form')).toHaveLength(1)
    expect(wrapper.findAll('input[name="confirmPassword"]')).toHaveLength(1)
  })
})
