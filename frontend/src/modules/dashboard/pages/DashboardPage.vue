<script setup lang="ts">
import { useAuthStore } from '../../../stores/auth'

const store = useAuthStore()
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

    <section class="dashboard-grid">
      <article class="dashboard-card">
        <h2>خرید هوشمندانه</h2>
        <p>محصولات را مقایسه کنید و بهترین گزینه را برای دستگاه خود پیدا کنید.</p>
      </article>
      <article class="dashboard-card">
        <h2>سفارشات شما</h2>
        <p>تاریخچه و جزئیات سفارشات به زودی در اینجا نمایش داده می‌شود.</p>
      </article>
    </section>
  </main>
</template>
