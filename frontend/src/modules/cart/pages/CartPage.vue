<script setup lang="ts">
import { ref } from 'vue'

import { mapAuthError } from '../../../core/errors'
import { cartApi, type CouponResult } from '../api'
import {
  formatMinor,
  toMinorUnits,
  useCartStore,
} from '../../../stores/cart'

const cart = useCartStore()
const code = ref('')
const result = ref<CouponResult | null>(null)
const error = ref<string | null>(null)
const busy = ref(false)

async function applyCoupon(): Promise<void> {
  error.value = null
  result.value = null
  if (!code.value.trim()) {
    error.value = 'کد کوپن را وارد کنید.'
    return
  }
  busy.value = true
  try {
    result.value = await cartApi.applyCoupon(
      code.value.trim(),
      cart.items.map((item) => ({
        title: item.title,
        unit_price_minor_units: toMinorUnits(item.price),
        currency: item.currency,
        quantity: item.quantity,
      })),
    )
  } catch (cause) {
    error.value = mapAuthError(cause)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <main class="cart-page">
    <h1>سبد خرید</h1>

    <p v-if="cart.items.length === 0" class="cart-empty" data-test="cart-empty">
      سبد خرید شما خالی است.
    </p>
    <ul v-else class="cart-items">
      <li v-for="item in cart.items" :key="item.id">
        <strong>{{ item.title }}</strong>
        <span>{{ item.price }} {{ item.currency }} × {{ item.quantity }}</span>
        <button type="button" @click="cart.remove(item.id)">حذف</button>
      </li>
    </ul>

    <section class="coupon-box">
      <h2>کد تخفیف</h2>
      <div class="coupon-controls">
        <input
          v-model="code"
          data-test="coupon-input"
          aria-label="کد کوپن"
          placeholder="کد کوپن را وارد کنید"
        />
        <button
          type="button"
          data-test="apply-coupon"
          :disabled="busy || cart.items.length === 0"
          @click="applyCoupon"
        >
          اعمال
        </button>
      </div>
      <p v-if="error" class="form-alert error" data-test="coupon-error" role="alert">
        {{ error }}
      </p>
      <p
        v-else-if="result"
        class="form-alert success"
        data-test="coupon-success"
        role="status"
      >
        کوپن {{ result.coupon_code }} اعمال شد. مبلغ نهایی:
        {{ formatMinor(result.final_total, result.currency) }} {{ result.currency }}
      </p>
    </section>

    <footer class="cart-total">
      <span>جمع کل:</span>
      <strong class="font-mono-num">
        {{
          result
            ? formatMinor(result.final_total, result.currency)
            : formatMinor(cart.totalMinorUnits, cart.currency)
        }}
        {{ result?.currency ?? cart.currency }}
      </strong>
    </footer>
  </main>
</template>
