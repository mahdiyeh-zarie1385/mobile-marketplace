import { createRouter, createWebHistory } from 'vue-router'

import { setSeo } from '../core/seo'

import AdminDashboardPage from '../modules/admin/pages/AdminDashboardPage.vue'
import { hasAdminRole } from '../modules/admin/guard'
import LoginPage from '../modules/auth/pages/LoginPage.vue'
import ProfilePage from '../modules/auth/pages/ProfilePage.vue'
import CartPage from '../modules/cart/pages/CartPage.vue'
import DashboardPage from '../modules/dashboard/pages/DashboardPage.vue'
import SellerDashboardPage from '../modules/dashboard/pages/SellerDashboardPage.vue'
import RegisterPage from '../modules/auth/pages/RegisterPage.vue'
import ProductCatalogPage from '../modules/catalog/pages/ProductCatalogPage.vue'
import ProductDetailPage from '../modules/catalog/pages/ProductDetailPage.vue'
import ProductFormPage from '../modules/catalog/pages/ProductFormPage.vue'
import ProductListPage from '../modules/catalog/pages/ProductListPage.vue'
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
      path: '/admin',
      name: 'admin',
      component: AdminDashboardPage,
      meta: { requiresAuth: true, requiresAdmin: true },
    },
    {
      path: '/cart',
      name: 'cart',
      component: CartPage,
      meta: { requiresAuth: true },
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: DashboardPage,
      meta: { requiresAuth: true },
    },
    {
      path: '/seller/dashboard',
      name: 'seller-dashboard',
      component: SellerDashboardPage,
      meta: { requiresAuth: true, requiresSeller: true },
    },
    {
      path: '/products',
      name: 'product-catalog',
      component: ProductCatalogPage,
      meta: {
        seoTitle: 'کاتالوگ محصولات',
        seoDescription: 'جستجو و مقایسه لوازم جانبی موبایل از فروشندگان معتبر.',
      },
    },
    {
      path: '/products/:id',
      name: 'product-detail',
      component: ProductDetailPage,
      props: true,
      meta: {
        seoTitle: 'جزئیات محصول',
        seoDescription: 'مشاهده جزئیات، قیمت و موجودی محصول.',
      },
    },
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
    {
      path: '/seller/products',
      name: 'product-list',
      component: ProductListPage,
      meta: { requiresAuth: true },
    },
    {
      path: '/seller/products/new',
      name: 'product-new',
      component: ProductFormPage,
      meta: { requiresAuth: true },
    },
    {
      path: '/seller/products/:id/edit',
      name: 'product-edit',
      component: ProductFormPage,
      props: true,
      meta: { requiresAuth: true },
    },
  ],
})

// UX-only guard; authorization is always enforced by the backend.
router.beforeEach((to) => {
  const store = useAuthStore()
  if (to.meta.requiresAuth && !store.token) {
    return { name: 'login' }
  }
  if (to.meta.requiresSeller && !store.user?.roles.includes('seller')) {
    return { name: 'dashboard' }
  }
  if (to.meta.requiresAdmin && !hasAdminRole(store.user?.roles ?? [])) {
    return { name: 'dashboard' }
  }
  return true
})

// Vue equivalent of Next.js Metadata: route-level title + description.
router.afterEach((to) => {
  setSeo(
    (to.meta.seoTitle as string | undefined) ?? 'مارکتپلیس لوازم جانبی موبایل',
    (to.meta.seoDescription as string | undefined) ??
      'فروشگاه آنلاین لوازم جانبی موبایل؛ قاب، شارژر، کابل و هدفون.',
  )
})
