<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { mapAuthError } from '../../../core/errors'
import { useToastStore } from '../../../stores/toast'
import { productApi } from '../api'
import type { Product } from '../types'

const toast = useToastStore()
const products = ref<Product[]>([])
const error = ref<string | null>(null)
const loading = ref(true)
const confirmingId = ref<string | null>(null)

async function load(): Promise<void> {
  loading.value = true
  error.value = null
  try {
    const result = await productApi.list()
    products.value = result.items
  } catch (cause) {
    error.value = mapAuthError(cause)
  } finally {
    loading.value = false
  }
}

async function archive(id: string): Promise<void> {
  error.value = null
  try {
    await productApi.archive(id)
    products.value = products.value.filter((product) => product.id !== id)
    confirmingId.value = null
    toast.success('محصول بایگانی شد.')
  } catch (cause) {
    error.value = mapAuthError(cause)
    toast.error(error.value)
  }
}

onMounted(load)
</script>

<template>
  <main>
    <h1>Your products</h1>
    <RouterLink to="/seller/products/new">Add product</RouterLink>

    <p v-if="error" data-test="error" role="alert">{{ error }}</p>
    <p v-else-if="loading">Loading products…</p>
    <p v-else-if="products.length === 0" data-test="empty">No products yet.</p>

    <ul v-else>
      <li v-for="product in products" :key="product.id" data-test="product-row">
        <strong>{{ product.title }}</strong>
        <span>{{ product.price }} {{ product.currency }}</span>
        <span>Stock: {{ product.stock_quantity }}</span>
        <span>Category: {{ product.category }}</span>
        <RouterLink :to="`/seller/products/${product.id}/edit`">Edit</RouterLink>
        <template v-if="confirmingId === product.id">
          <button type="button" data-test="confirm-delete" @click="archive(product.id)">
            Confirm delete
          </button>
          <button type="button" @click="confirmingId = null">Cancel</button>
        </template>
        <button v-else type="button" data-test="delete" @click="confirmingId = product.id">
          Delete
        </button>
      </li>
    </ul>
  </main>
</template>
