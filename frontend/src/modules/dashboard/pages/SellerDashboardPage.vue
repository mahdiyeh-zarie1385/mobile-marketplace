<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

import SkeletonCard from '../../../components/ui/SkeletonCard.vue'
import { productApi } from '../../catalog/api'
import type { Product } from '../../catalog/types'
import { sellerApi } from '../../sellers/api'
import type { SellerProfile } from '../../sellers/types'

const LOW_STOCK_THRESHOLD = 5

const profile = ref<SellerProfile | null>(null)
const products = ref<Product[]>([])
const error = ref<string | null>(null)
const loading = ref(true)

const sellerStats = computed(() => [
  { label: 'کل محصولات', value: products.value.length, preview: false },
  {
    label: 'محصولات فعال',
    value: products.value.filter((item) => item.status === 'active').length,
    preview: false,
  },
  {
    label: 'موجودی کم',
    value: products.value.filter(
      (item) => item.status === 'active' && item.stock_quantity <= LOW_STOCK_THRESHOLD,
    ).length,
    preview: false,
  },
  { label: 'در انتظار آمادهسازی', value: 3, preview: true },
])

onMounted(async () => {
  try {
    profile.value = await sellerApi.getMine()
    const result = await productApi.list()
    products.value = result.items
  } catch {
    error.value = 'اطلاعات فروشگاه در دسترس نیست.'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <main class="dashboard-shell">
    <section class="dashboard-card">
      <span class="card-badge">داشبورد فروشنده</span>
      <h1 v-if="profile">{{ profile.shop_name }}</h1>
      <h1 v-else>فروشگاه من</h1>
      <p v-if="profile">مدیریت پروفایل و محصولات فروشگاه خود را در اینجا انجام دهید.</p>

      <p v-if="error" class="form-alert error" role="alert">{{ error }}</p>
      <div v-else-if="loading" class="dashboard-stats">
        <SkeletonCard v-for="index in 4" :key="index" :lines="2" />
      </div>

      <div v-if="profile" class="dashboard-actions">
        <RouterLink class="btn-primary" to="/seller/products/new">افزودن محصول</RouterLink>
        <RouterLink data-test="products-link" to="/seller/products">
          مدیریت محصولات
        </RouterLink>
        <RouterLink to="/sellers/me/edit">ویرایش پروفایل</RouterLink>
        <RouterLink :to="`/sellers/${profile.slug}`">مشاهده فروشگاه</RouterLink>
      </div>
    </section>

    <section class="dashboard-stats" aria-label="آمار فروشنده">
      <article
        v-for="stat in sellerStats"
        :key="stat.label"
        class="stat-card"
        data-test="seller-stat"
      >
        <span class="stat-label">{{ stat.label }}</span>
        <strong>{{ stat.value.toLocaleString('fa-IR') }}</strong>
        <small v-if="stat.preview" class="preview-badge">پیش نمایش</small>
        <small v-else>از کاتالوگ فعلی</small>
      </article>
    </section>

    <section class="dashboard-card" data-test="fulfillment-panel">
      <h2>آمادهسازی سفارشات</h2>
      <p>سفارشات ورودی و وضعیت آمادهسازی به زودی از سرویس سفارشات نمایش داده می‌شوند.</p>
      <div class="dashboard-actions">
        <RouterLink to="/seller/products">مدیریت موجودی</RouterLink>
        <RouterLink to="/sellers/me/edit">تکمیل پروفایل</RouterLink>
      </div>
    </section>

    <section v-if="profile" class="dashboard-card">
      <h2>اطلاعات فروشنده</h2>
      <p><strong>نام:</strong> {{ profile.name }}</p>
      <p><strong>بیوگرافی:</strong> {{ profile.bio || '—' }}</p>
      <p v-for="(value, key) in profile.contact_info" :key="key">
        <strong>{{ key }}:</strong> {{ value }}
      </p>
    </section>

    <section class="dashboard-card">
      <h2>محصولات من</h2>
      <p v-if="products.length === 0">هنوز محصولی ثبت نکرده‌اید.</p>
      <ul v-else class="dashboard-product-list">
        <li v-for="product in products" :key="product.id">
          <strong>{{ product.title }}</strong>
          <span>{{ product.price }} {{ product.currency }}</span>
          <span>موجودی: {{ product.stock_quantity }}</span>
          <RouterLink :to="`/seller/products/${product.id}/edit`">ویرایش</RouterLink>
        </li>
      </ul>
    </section>

    <p class="dashboard-note">شاخص «در انتظار آمادهسازی» پیش نمایش است تا سرویس سفارشات متصل شود.</p>
  </main>
</template>
