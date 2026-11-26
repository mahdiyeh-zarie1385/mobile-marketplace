import { createRouter, createWebHistory } from 'vue-router'

import LoginPage from '../modules/auth/pages/LoginPage.vue'
import ProfilePage from '../modules/auth/pages/ProfilePage.vue'
import RegisterPage from '../modules/auth/pages/RegisterPage.vue'
import SellerProfileEditPage from '../modules/sellers/pages/SellerProfileEditPage.vue'
import SellerStorefrontPage from '../modules/sellers/pages/SellerStorefrontPage.vue'
import { useAuthStore } from '../stores/auth'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/login' },
    { path: '/login', name: 'login', component: LoginPage },
    { path: '/register', name: 'register', component: RegisterPage },
    {
      path: '/profile',
      name: 'profile',
      component: ProfilePage,
      meta: { requiresAuth: true },
    },
    {
      path: '/sellers/me/edit',
      name: 'seller-profile-edit',
      component: SellerProfileEditPage,
      meta: { requiresAuth: true },
    },
    {
      path: '/sellers/:slug',
      name: 'seller-storefront',
      component: SellerStorefrontPage,
      props: true,
    },
  ],
})

// UX-only guard; authorization is always enforced by the backend.
router.beforeEach((to) => {
  if (to.meta.requiresAuth && !useAuthStore().token) {
    return { name: 'login' }
  }
  return true
})
