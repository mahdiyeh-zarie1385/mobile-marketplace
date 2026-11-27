<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'

import AuthLayout from '../../../components/layout/AuthLayout.vue'
import { dashboardPathForRoles } from '../redirect'
import { useAuthStore } from '../../../stores/auth'

const store = useAuthStore()
const router = useRouter()
const email = ref('')
const password = ref('')
const localError = ref<string | null>(null)
const success = ref(false)

async function submit(): Promise<void> {
  localError.value = null
  success.value = false
  if (!email.value.trim()) {
    localError.value = 'ایمیل الزامی است.'
    return
  }
  if (!password.value) {
    localError.value = 'رمز عبور الزامی است.'
    return
  }
  success.value = await store.login(email.value, password.value)
  if (success.value) {
    await router.push(dashboardPathForRoles(store.user?.roles ?? []))
  }
}
</script>

<template>
  <AuthLayout>
    <div class="card-header">
      <span class="card-badge">خوش آمدید</span>
      <h2>ورود به حساب کاربری</h2>
      <p>از جایی که متوقف شدید ادامه دهید و لوازم جانبی مورد علاقه بعدی خود را کشف کنید.</p>
    </div>

    <form class="auth-form" @submit.prevent="submit">
      <div class="field">
        <label for="email">ایمیل</label>
        <input
          id="email"
          class="auth-input"
          name="email"
          type="email"
          placeholder="you@example.com"
          v-model="email"
          autocomplete="email"
        />
      </div>
      <div class="field">
        <label for="password">رمز عبور</label>
        <input
          id="password"
          class="auth-input"
          name="password"
          type="password"
          placeholder="رمز عبور خود را وارد کنید"
          v-model="password"
          autocomplete="current-password"
        />
      </div>
      <p v-if="localError || store.errorMessage" class="form-alert error" data-test="error" role="alert">
        {{ localError || store.errorMessage }}
      </p>
      <p v-if="success" class="form-alert success" data-test="success">با موفقیت وارد شدید.</p>
      <button class="btn-primary" type="submit" :disabled="store.busy">ورود</button>
    </form>

    <p class="card-footer">
      تازه به بازار پیوسته‌اید؟
      <RouterLink to="/register">ایجاد حساب کاربری</RouterLink>
    </p>
  </AuthLayout>
</template>
