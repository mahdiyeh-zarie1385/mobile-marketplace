<script setup lang="ts">
import { ref } from 'vue'

import { useAuthStore } from '../../../stores/auth'

const store = useAuthStore()
const email = ref('')
const password = ref('')
const confirmPassword = ref('')
const localError = ref<string | null>(null)
const success = ref(false)

async function submit(): Promise<void> {
  localError.value = null
  success.value = false
  if (!email.value.trim()) {
    localError.value = 'Email is required.'
    return
  }
  if (password.value.length < 8) {
    localError.value = 'Password must be at least 8 characters.'
    return
  }
  if (password.value !== confirmPassword.value) {
    localError.value = 'Passwords do not match.'
    return
  }
  success.value = await store.register(email.value, password.value)
}
</script>

<template>
  <main>
    <h1>Create an account</h1>
    <form @submit.prevent="submit">
      <div>
        <label for="email">Email</label>
        <input id="email" name="email" type="email" v-model="email" autocomplete="email" />
      </div>
      <div>
        <label for="password">Password</label>
        <input
          id="password"
          name="password"
          type="password"
          v-model="password"
          autocomplete="new-password"
        />
      </div>
      <div>
        <label for="confirmPassword">Confirm password</label>
        <input
          id="confirmPassword"
          name="confirmPassword"
          type="password"
          v-model="confirmPassword"
          autocomplete="new-password"
        />
      </div>
      <p v-if="localError || store.errorMessage" data-test="error" role="alert">
        {{ localError || store.errorMessage }}
      </p>
      <p v-if="success" data-test="success">Account created. Please sign in.</p>
      <button type="submit" :disabled="store.busy">Register</button>
    </form>
    <RouterLink to="/login">Already have an account? Sign in</RouterLink>
  </main>
</template>
