<script setup lang="ts">
import { ref } from 'vue'

import { useAuthStore } from '../../../stores/auth'

const store = useAuthStore()
const email = ref('')
const password = ref('')
const localError = ref<string | null>(null)
const success = ref(false)

async function submit(): Promise<void> {
  localError.value = null
  success.value = false
  if (!email.value.trim()) {
    localError.value = 'Email is required.'
    return
  }
  if (!password.value) {
    localError.value = 'Password is required.'
    return
  }
  success.value = await store.login(email.value, password.value)
}
</script>

<template>
  <main>
    <h1>Sign in</h1>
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
          autocomplete="current-password"
        />
      </div>
      <p v-if="localError || store.errorMessage" data-test="error" role="alert">
        {{ localError || store.errorMessage }}
      </p>
      <p v-if="success" data-test="success">Signed in successfully.</p>
      <button type="submit" :disabled="store.busy">Sign in</button>
    </form>
    <RouterLink to="/register">Create an account</RouterLink>
  </main>
</template>
