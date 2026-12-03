<script setup lang="ts">
import { useAuthStore } from '../../../stores/auth'

const store = useAuthStore()

// Order/cart APIs do not exist yet (F-024/F-009); these are clearly labeled previews.
const buyerStats = [
  { label: 'سفارشات فعال', value: 2 },
  { label: 'آیتم‌های سبد خرید', value: 3 },
  { label: 'محصولات مقایسه شده', value: 4 },
  { label: 'علاقه مندی‌ها', value: 6 },
]
</script>

<template>
  <main class="dashboard-shell">
    <section class="dashboard-card">
      <span class="card-badge">داشبورد مشتری</span>
      <h1>
        خوش آمدید{{ store.user ? `، ${store.displayName ?? store.user.email}` : '' }}
      </h1>
      <p>لوازم جانبی مورد علاقه خود را کشف کرده و با خیال راحت خرید کنید.</p>
      <div class="dashboard-actions">
        <RouterLink
          class="btn-primary"
          data-test="catalog-link"
          to="/products"
        >
          مشاهده محصولات
        </RouterLink>
        <RouterLink to="/profile">پروفایل من</RouterLink>
      </div>
    </section>

    <section class="dashboard-stats" aria-label="آمار خریدار">
      <article v-for="stat in buyerStats" :key="stat.label" class="stat-card" data-test="buyer-stat">
        <span class="stat-label">{{ stat.label }}</span>
        <strong>{{ stat.value.toLocaleString('fa-IR') }}</strong>
        <small class="preview-badge">پیش نمایش</small>
      </article>
    </section>

    <section class="dashboard-grid">
      <article class="dashboard-card">
        <h2>خرید هوشمندانه</h2>
        <p>محصولات را مقایسه کنید و بهترین گزینه را برای دستگاه خود پیدا کنید.</p>
        <div class="dashboard-actions">
          <RouterLink data-test="compare-link" to="/products">مقایسه محصولات</RouterLink>
        </div>
      </article>
      <article class="dashboard-card">
        <h2>سفارشات شما</h2>
        <p>تاریخچه و جزئیات سفارشات به زودی در اینجا نمایش داده می‌شود.</p>
        <div class="dashboard-actions">
          <RouterLink data-test="orders-link" to="/profile">پیگیری سفارشات</RouterLink>
        </div>
      </article>
    </section>

    <p class="dashboard-note">اعداد پیش نمایش تا اتصال سرویس سبد خرید و سفارشات نمایش داده می‌شوند.</p>
  </main>
</template>
