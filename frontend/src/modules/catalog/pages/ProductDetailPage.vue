<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { mapAuthError } from '../../../core/errors'
import { catalogApi } from '../api'
import type { CatalogProduct } from '../types'

const props = defineProps<{ id: string }>()

const product = ref<CatalogProduct | null>(null)
const error = ref<string | null>(null)
const loading = ref(true)

onMounted(async () => {
  try {
    product.value = await catalogApi.get(props.id)
  } catch (cause) {
    error.value = mapAuthError(cause)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <main>
    <p v-if="error" data-test="error" role="alert">{{ error }}</p>
    <p v-else-if="loading">Loading product…</p>
    <article v-else-if="product">
      <h1>{{ product.title }}</h1>
      <p>{{ product.description }}</p>
      <p>{{ product.price }} {{ product.currency }}</p>
      <p>Category: {{ product.category }}</p>
      <p>Stock: {{ product.stock_quantity }}</p>
      <p>Sold by {{ product.shop_name }}</p>
      <img
        v-for="image in product.images"
        :key="image"
        :src="image"
        :alt="product.title"
      />
    </article>
  </main>
</template>
