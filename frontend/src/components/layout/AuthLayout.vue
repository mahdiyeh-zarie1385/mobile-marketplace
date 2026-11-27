<script setup lang="ts">
import AppNavbar from './AppNavbar.vue'
</script>

<template>
  <div class="auth-page">
    <AppNavbar />

    <main class="auth-shell">
      <section class="hero" data-test="hero">
        <div class="hero-content">
          <span class="eyebrow">مجموعه‌ای ویژه برای دستگاه‌های شما</span>
          <h1>همه چیز برای دستگاه‌های شما.</h1>
          <p>
            قاب، شارژر، کابل و هدفون از فروشندگان معتبر —
            همه در یک بازار آنلاین ساده و زیبا.
          </p>
          <ul class="hero-points">
            <li><span aria-hidden="true">✓</span> لوازم جانبی منتخب</li>
            <li><span aria-hidden="true">✓</span> ارسال سریع و قابل ردیابی</li>
            <li><span aria-hidden="true">✓</span> پرداخت امن</li>
          </ul>
        </div>
        <div class="hero-art" aria-hidden="true">
          <span class="orb orb-one"></span>
          <span class="orb orb-two"></span>
          <div class="showcase-card">
            <span class="showcase-icon">◐</span>
            <span class="showcase-copy"><strong>فصل جدید</strong><small>پرفروش‌ترین‌ها</small></span>
          </div>
        </div>
      </section>

      <section class="auth-card" data-test="auth-card">
        <slot />
      </section>
    </main>

    <footer class="auth-footer">
      <span>© ۲۰۲۶ مارکتپلیس لوازم جانبی موبایل</span>
      <span>ساخته شده برای خریداران و فروشندگان.</span>
    </footer>
  </div>
</template>
