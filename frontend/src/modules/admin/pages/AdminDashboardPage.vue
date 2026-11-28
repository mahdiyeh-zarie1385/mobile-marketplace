<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { adminApi } from '../api'
import type { AdminProduct, AdminSeller, AdminUser } from '../types'

type Tab = 'users' | 'sellers' | 'products' | 'orders'

const activeTab = ref<Tab>('users')
const users = ref<AdminUser[]>([])
const sellers = ref<AdminSeller[]>([])
const products = ref<AdminProduct[]>([])
const rejectReason = ref('')
const error = ref<string | null>(null)
const loading = ref(false)

async function loadUsers(): Promise<void> {
  users.value = (await adminApi.listUsers()).items
}

async function loadSellers(): Promise<void> {
  sellers.value = (await adminApi.listSellers()).items
}

async function loadProducts(): Promise<void> {
  products.value = (await adminApi.listProducts()).items
}

async function load(): Promise<void> {
  loading.value = true
  error.value = null
  try {
    if (activeTab.value === 'users') await loadUsers()
    if (activeTab.value === 'sellers') await loadSellers()
    if (activeTab.value === 'products') await loadProducts()
  } catch {
    error.value = 'اطلاعات مدیریتی در دسترس نیست.'
  } finally {
    loading.value = false
  }
}

function select(tab: Tab): void {
  activeTab.value = tab
  void load()
}

async function approve(id: string): Promise<void> {
  error.value = null
  try {
    const updated = await adminApi.approveSeller(id)
    sellers.value = sellers.value.map((seller) =>
      seller.id === id ? updated : seller,
    )
  } catch {
    error.value = 'تایید فروشنده ناموفق بود.'
  }
}

async function reject(id: string): Promise<void> {
  error.value = null
  if (!rejectReason.value.trim()) {
    error.value = 'لطفاً دلیل رد را وارد کنید.'
    return
  }
  try {
    const updated = await adminApi.rejectSeller(id, rejectReason.value.trim())
    sellers.value = sellers.value.map((seller) =>
      seller.id === id ? updated : seller,
    )
    rejectReason.value = ''
  } catch {
    error.value = 'رد فروشنده ناموفق بود.'
  }
}

onMounted(load)
</script>

<template>
  <div class="admin-shell">
    <aside class="admin-sidebar">
      <span class="card-badge">پنل مدیریت</span>
      <h2>مدیریت بازار</h2>
      <nav aria-label="منوی مدیریت">
        <button
          type="button"
          :class="{ active: activeTab === 'users' }"
          data-test="tab-users"
          @click="select('users')"
        >
          کاربران
        </button>
        <button
          type="button"
          :class="{ active: activeTab === 'sellers' }"
          data-test="tab-sellers"
          @click="select('sellers')"
        >
          فروشندگان
        </button>
        <button
          type="button"
          :class="{ active: activeTab === 'products' }"
          data-test="tab-products"
          @click="select('products')"
        >
          محصولات
        </button>
        <button
          type="button"
          :class="{ active: activeTab === 'orders' }"
          data-test="tab-orders"
          @click="select('orders')"
        >
          سفارشات
        </button>
      </nav>
    </aside>

    <main class="admin-content">
      <p v-if="error" class="form-alert error" role="alert">{{ error }}</p>
      <p v-else-if="loading">در حال بارگذاری…</p>

      <template v-else-if="activeTab === 'users'">
        <h1>کاربران</h1>
        <ul class="admin-list">
          <li v-for="user in users" :key="user.id">
            <strong>{{ user.email }}</strong>
            <span>{{ user.roles.join('، ') }}</span>
            <span>{{ user.status }}</span>
          </li>
        </ul>
        <p v-if="users.length === 0">کاربری یافت نشد.</p>
      </template>

      <template v-else-if="activeTab === 'sellers'">
        <h1>فروشندگان</h1>
        <div class="admin-reject-box">
          <input
            v-model="rejectReason"
            data-test="reject-reason"
            placeholder="دلیل رد فروشنده"
            aria-label="دلیل رد"
          />
        </div>
        <ul class="admin-list">
          <li v-for="seller in sellers" :key="seller.id">
            <strong>{{ seller.shop_name }}</strong>
            <span>{{ seller.status }}</span>
            <button
              type="button"
              data-test="approve-seller"
              @click="approve(seller.id)"
            >
              تایید
            </button>
            <button
              type="button"
              data-test="reject-seller"
              @click="reject(seller.id)"
            >
              رد
            </button>
          </li>
        </ul>
        <p v-if="sellers.length === 0">فروشنده‌ای یافت نشد.</p>
      </template>

      <template v-else-if="activeTab === 'products'">
        <h1>محصولات</h1>
        <ul class="admin-list">
          <li v-for="product in products" :key="product.id">
            <strong>{{ product.title }}</strong>
            <span>{{ product.price }} {{ product.currency }}</span>
            <span>{{ product.status }}</span>
          </li>
        </ul>
        <p v-if="products.length === 0">محصولی یافت نشد.</p>
      </template>

      <template v-else>
        <h1>سفارشات</h1>
        <p data-test="orders-placeholder">مدیریت سفارشات به زودی در دسترس خواهد بود.</p>
      </template>
    </main>
  </div>
</template>
