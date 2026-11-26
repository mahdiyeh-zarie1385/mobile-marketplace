<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { mapAuthError } from '../../../core/errors'
import { productApi } from '../api'
import type { ProductPayload } from '../types'

const props = withDefaults(defineProps<{ id?: string | null }>(), { id: null })

const title = ref('')
const description = ref('')
const price = ref('')
const currency = ref('EUR')
const stockQuantity = ref('0')
const category = ref('')
const images = ref('')
const error = ref<string | null>(null)
const success = ref<string | null>(null)
const busy = ref(false)

onMounted(async () => {
  if (!props.id) return
  try {
    const product = await productApi.get(props.id)
    title.value = product.title
    description.value = product.description
    price.value = product.price
    currency.value = product.currency
    stockQuantity.value = String(product.stock_quantity)
    category.value = product.category
    images.value = product.images.join(', ')
  } catch (cause) {
    error.value = mapAuthError(cause)
  }
})

function validate(): ProductPayload | null {
  error.value = null
  success.value = null
  if (title.value.trim().length < 2) {
    error.value = 'Title must be at least 2 characters.'
    return null
  }
  if (category.value.trim().length < 2) {
    error.value = 'Category must be at least 2 characters.'
    return null
  }
  if (!/^\d+(\.\d{1,2})?$/.test(price.value.trim()) || Number(price.value) <= 0) {
    error.value = 'Price must be positive with at most 2 decimal places.'
    return null
  }
  if (!/^\d+$/.test(stockQuantity.value.trim())) {
    error.value = 'Stock must be a non-negative whole number.'
    return null
  }
  return {
    title: title.value.trim(),
    description: description.value,
    price: price.value.trim(),
    currency: currency.value.trim().toUpperCase(),
    stock_quantity: Number(stockQuantity.value),
    category: category.value.trim(),
    images: images.value
      .split(',')
      .map((url) => url.trim())
      .filter(Boolean),
  }
}

async function submit(): Promise<void> {
  const payload = validate()
  if (!payload) return
  busy.value = true
  try {
    if (props.id) {
      await productApi.update(props.id, payload)
      success.value = 'Product updated.'
    } else {
      await productApi.create(payload)
      success.value = 'Product created.'
    }
  } catch (cause) {
    error.value = mapAuthError(cause)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <main>
    <h1>{{ props.id ? 'Edit product' : 'Add product' }}</h1>
    <form @submit.prevent="submit">
      <div>
        <label for="title">Title</label>
        <input id="title" name="title" v-model="title" />
      </div>
      <div>
        <label for="description">Description</label>
        <textarea id="description" name="description" v-model="description"></textarea>
      </div>
      <div>
        <label for="price">Price</label>
        <input id="price" name="price" v-model="price" inputmode="decimal" />
      </div>
      <div>
        <label for="currency">Currency</label>
        <input id="currency" name="currency" v-model="currency" />
      </div>
      <div>
        <label for="stock_quantity">Stock quantity</label>
        <input id="stock_quantity" name="stock_quantity" v-model="stockQuantity" />
      </div>
      <div>
        <label for="category">Category</label>
        <input id="category" name="category" v-model="category" />
      </div>
      <div>
        <label for="images">Image URLs (comma separated)</label>
        <input id="images" name="images" v-model="images" />
      </div>
      <p v-if="error" data-test="error" role="alert">{{ error }}</p>
      <p v-if="success" data-test="success">{{ success }}</p>
      <button type="submit" :disabled="busy">Save product</button>
    </form>
    <RouterLink to="/seller/products">Back to products</RouterLink>
  </main>
</template>
