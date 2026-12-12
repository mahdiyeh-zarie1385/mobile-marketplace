<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from 'vue'

import ProductCardSkeleton from '../../../components/ui/ProductCardSkeleton.vue'
import { mapAuthError } from '../../../core/errors'
import { catalogApi } from '../api'
import type { CatalogProduct } from '../types'

const q = ref('')
const category = ref('')
const minPrice = ref('')
const maxPrice = ref('')
const currency = ref('EUR')
const discountFilter = ref('')
const page = ref(1)
const pageSize = ref(12)
const items = ref<CatalogProduct[]>([])
const total = ref(0)
const error = ref<string | null>(null)
const loading = ref(true)

function params() {
  return {
    q: q.value,
    category: category.value,
    min_price: minPrice.value,
    max_price: maxPrice.value,
    currency: currency.value,
    min_discount_percent: discountFilter.value ? Number(discountFilter.value) : null,
    page: page.value,
    page_size: pageSize.value,
  }
}

async function load(append = false): Promise<void> {
  loading.value = true
  error.value = null
  try {
    const result = await catalogApi.list(params())
    items.value = append ? [...items.value, ...result.items] : result.items
    total.value = result.total
  } catch (cause) {
    error.value = mapAuthError(cause)
  } finally {
    loading.value = false
  }
}

function applyFilters(): void {
  page.value = 1
  void load()
}

function clearFilters(): void {
  q.value = ''
  category.value = ''
  minPrice.value = ''
  maxPrice.value = ''
  currency.value = 'EUR'
  discountFilter.value = ''
  applyFilters()
}

function loadMore(): void {
  if (items.value.length >= total.value) return
  page.value += 1
  void load(true)
}

let searchTimer: ReturnType<typeof setTimeout> | undefined
watch(q, () => {
  if (searchTimer) clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    page.value = 1
    void load()
  }, 300)
})

function nextPage(): void {
  page.value += 1
  void load()
}

function previousPage(): void {
  if (page.value > 1) {
    page.value -= 1
    void load()
  }
}

onMounted(load)
onUnmounted(() => {
  if (searchTimer) clearTimeout(searchTimer)
})
</script>

<template>
  <main>
    <h1>Product catalog</h1>
    <form @submit.prevent="applyFilters" data-test="filters">
      <input name="q" v-model="q" placeholder="Search products" aria-label="Search" />
      <input name="category" v-model="category" placeholder="Category" aria-label="Category" />
      <input name="min_price" v-model="minPrice" placeholder="Min price" aria-label="Minimum price" />
      <input name="max_price" v-model="maxPrice" placeholder="Max price" aria-label="Maximum price" />
      <select name="currency" v-model="currency" aria-label="Currency">
        <option value="EUR">EUR</option>
        <option value="USD">USD</option>
        <option value="JPY">JPY</option>
      </select>
      <select name="min_discount_percent" v-model="discountFilter" data-test="discount-filter" aria-label="Minimum discount">
        <option value="">All discounts</option>
        <option value="10">10%+</option>
        <option value="20">20%+</option>
        <option value="30">30%+</option>
        <option value="50">50%+</option>
      </select>
      <button type="submit" data-test="apply">Apply filters</button>
    </form>

    <p v-if="error" data-test="error" role="alert">
      {{ error }}
      <button type="button" data-test="retry" @click="() => load()">Retry</button>
    </p>
    <div v-else-if="loading" class="product-grid">
      <ProductCardSkeleton v-for="index in 6" :key="index" />
    </div>
    <template v-else>
      <p v-if="items.length === 0" data-test="empty">
        No products found.
        <button type="button" data-test="clear" @click="clearFilters">Clear filters</button>
      </p>
      <div v-else class="product-grid">
        <article v-for="product in items" :key="product.id" data-test="product-card">
          <img v-if="product.images.length" :src="product.images[0]" :alt="product.title" />
          <h2>{{ product.title }}</h2>
          <p>
            {{ product.discount_price ? product.discount_price : product.price }}
            {{ product.discount_currency ?? product.currency }}
            <span v-if="product.discount_percent" class="discount-badge" data-test="discount-badge">
              {{ product.discount_percent }}% تخفیف
            </span>
          </p>
          <p>{{ product.category }} · Stock: {{ product.stock_quantity }}</p>
          <p>Sold by {{ product.shop_name }}</p>
          <RouterLink
            data-test="detail-link"
            :to="`/products/${product.id}`"
          >
            View details
          </RouterLink>
        </article>
      </div>
      <button
        v-if="items.length < total"
        type="button"
        class="load-more"
        data-test="load-more"
        @click="loadMore"
      >
        Load more
      </button>
      <nav>
        <button type="button" :disabled="page === 1" @click="previousPage">Previous</button>
        <span>Page {{ page }} of {{ Math.max(1, Math.ceil(total / pageSize)) }}</span>
        <button
          type="button"
          data-test="next-page"
          :disabled="page * pageSize >= total"
          @click="nextPage"
        >
          Next
        </button>
      </nav>
    </template>
  </main>
</template>
