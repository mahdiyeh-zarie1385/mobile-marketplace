<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { productApi } from '../../catalog/api'
import type { Product } from '../../catalog/types'
import { sellerApi } from '../../sellers/api'
import type { SellerProfile } from '../../sellers/types'

const profile = ref<SellerProfile | null>(null)
const products = ref<Product[]>([])
const error = ref<string | null>(null)
const loading = ref(true)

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
      <p v-else-if="loading">در حال بارگذاری…</p>

      <div v-if="profile" class="dashboard-actions">
        <RouterLink class="btn-primary" to="/seller/products/new">افزودن محصول</RouterLink>
        <RouterLink data-test="products-link" to="/seller/products">
          مدیریت محصولات
        </RouterLink>
        <RouterLink to="/sellers/me/edit">ویرایش پروفایل</RouterLink>
        <RouterLink :to="`/sellers/${profile.slug}`">مشاهده فروشگاه</RouterLink>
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
  </main>
</template>
