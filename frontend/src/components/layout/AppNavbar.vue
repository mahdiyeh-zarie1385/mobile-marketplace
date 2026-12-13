<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'

import { hasAdminRole } from '../../modules/admin/guard'
import { useAuthStore } from '../../stores/auth'
import { useThemeStore } from '../../stores/theme'

const store = useAuthStore()
const theme = useThemeStore()
const router = useRouter()
const isAdmin = computed(() => hasAdminRole(store.user?.roles ?? []))

async function logout(): Promise<void> {
  store.logout()
  await router.push('/login')
}
</script>

<template>
  <header class="top-nav" data-test="top-nav">
    <RouterLink to="/products" class="brand">
      <span class="brand-mark" data-test="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" width="22" height="22" fill="none">
          <rect x="6" y="2" width="12" height="20" rx="3" fill="currentColor" opacity=".9" />
          <rect x="8" y="5" width="8" height="13" rx="1.5" fill="#fff" opacity=".85" />
          <circle cx="12" cy="19.3" r="1" fill="currentColor" />
        </svg>
      </span>
      <span class="brand-name">مارکتپلیس لوازم جانبی موبایل</span>
    </RouterLink>

    <nav class="nav-links" aria-label="منوی اصلی">
      <RouterLink to="/products">فروشگاه</RouterLink>
      <RouterLink v-if="store.token" to="/cart">سبد خرید</RouterLink>
      <RouterLink v-if="isAdmin" to="/admin" data-test="admin-link">
        پنل مدیریت
      </RouterLink>
      <button
        type="button"
        class="nav-theme"
        data-test="theme-toggle"
        :aria-label="theme.isDark ? 'روشن کردن حالت شب' : 'فعال کردن حالت شب'"
        :aria-pressed="theme.isDark"
        @click="theme.toggle()"
      >
        {{ theme.isDark ? '☀' : '☾' }}
      </button>
      <template v-if="store.token">
        <span class="nav-user" data-test="nav-user">{{ store.displayName }}</span>
        <button
          type="button"
          class="nav-logout"
          data-test="logout"
          @click="logout"
        >
          خروج
        </button>
      </template>
      <template v-else>
        <RouterLink to="/login">ورود</RouterLink>
        <RouterLink to="/register" class="nav-cta">ثبت نام</RouterLink>
      </template>
    </nav>
  </header>
</template>
