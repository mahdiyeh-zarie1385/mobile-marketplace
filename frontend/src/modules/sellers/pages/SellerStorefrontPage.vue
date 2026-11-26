<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { mapAuthError } from '../../../core/errors'
import { sellerApi } from '../api'
import type { PublicSellerProfile } from '../types'

const props = defineProps<{ slug: string }>()

const profile = ref<PublicSellerProfile | null>(null)
const error = ref<string | null>(null)
const loading = ref(true)

onMounted(async () => {
  try {
    profile.value = await sellerApi.getBySlug(props.slug)
  } catch (cause) {
    error.value = mapAuthError(cause)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <main>
    <section v-if="profile">
      <h1>{{ profile.shop_name }}</h1>
      <h2>Seller: {{ profile.name }}</h2>
      <p>{{ profile.bio }}</p>
      <ul>
        <li v-for="(value, key) in profile.contact_info" :key="key">
          {{ key }}: {{ value }}
        </li>
      </ul>
      <div data-test="products-placeholder">Products coming soon.</div>
    </section>
    <p v-else-if="error" data-test="error" role="alert">{{ error }}</p>
    <p v-else-if="loading">Loading storefront…</p>
  </main>
</template>
