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
const confirmPassword = ref('')
const localError = ref<string | null>(null)
const success = ref(false)

async function submit(): Promise<void> {
  localError.value = null
  success.value = false
  if (!email.value.trim()) {
    localError.value = 'ایمیل الزامی است.'
    return
  }
  if (password.value.length < 8) {
    localError.value = 'رمز عبور باید حداقل ۸ کاراکتر باشد.'
    return
  }
  if (password.value !== confirmPassword.value) {
    localError.value = 'رمز عبور و تکرار آن یکسان نیستند.'
    return
  }
  const normalizedEmail = email.value.trim()
  success.value = await store.register(normalizedEmail, password.value)
  if (success.value) {
    const loggedIn = await store.login(normalizedEmail, password.value)
    if (loggedIn) {
      await router.push(dashboardPathForRoles(store.user?.roles ?? []))
    }
  }
}
</script>

<template>
  <AuthLayout>
    <div class="card-header">
      <span class="card-badge">به بازار بپیوندید</span>
      <h2>ایجاد حساب کاربری</h2>
      <p>هوشمندانه خرید کنید، راحت بفروشید و تمام لوازم جانبی مورد علاقه خود را در یک جا نگه دارید.</p>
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
          placeholder="حداقل ۸ کاراکتر"
          v-model="password"
          autocomplete="new-password"
        />
      </div>
      <div class="field">
        <label for="confirmPassword">تکرار رمز عبور</label>
        <input
          id="confirmPassword"
          class="auth-input"
          name="confirmPassword"
          type="password"
          placeholder="رمز عبور را دوباره وارد کنید"
          v-model="confirmPassword"
          autocomplete="new-password"
        />
      </div>
      <p v-if="localError || store.errorMessage" class="form-alert error" data-test="error" role="alert">
        {{ localError || store.errorMessage }}
      </p>
      <p v-if="success" class="form-alert success" data-test="success">حساب شما ایجاد شد. لطفاً وارد شوید.</p>
      <button class="btn-primary" type="submit" :disabled="store.busy">ثبت نام</button>
    </form>

    <p class="card-footer">
      از قبل حساب دارید؟
      <RouterLink to="/login">وارد شوید</RouterLink>
    </p>
  </AuthLayout>
</template>
