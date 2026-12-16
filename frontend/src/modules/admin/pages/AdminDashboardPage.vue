<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'

import { apiErrorMessage } from '../../../core/errors'
import { adminApi } from '../api'
import type { AdminCoupon, AdminProduct, AdminSeller, AdminUser } from '../types'

type Tab = 'overview' | 'users' | 'sellers' | 'products' | 'coupons' | 'orders'
type Row = AdminUser | AdminSeller | AdminProduct

const PAGE_SIZE = 5

const activeTab = ref<Tab>('users')
const users = ref<AdminUser[]>([])
const sellers = ref<AdminSeller[]>([])
const products = ref<AdminProduct[]>([])
const coupons = ref<AdminCoupon[]>([])
const couponCode = ref('')
const couponPercentage = ref('10')
const couponExpiry = ref('')

// Match the backend's date.today() rule: today is allowed, earlier dates are not.
const now = new Date()
const minExpiryDate = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`
const rejectReason = ref('')
const searchQuery = ref('')
const currentPage = ref(1)
const error = ref<string | null>(null)
const loading = ref(false)

const stats = reactive({
  totalUsers: 1284,
  totalProducts: 3560,
  pendingSellers: 12,
  totalOrders: 890,
})

// FR-ADM-011: operational metrics. Values without a backend endpoint are previews.
const operationalMetrics = [
  { label: 'ثبت نام های جدید', value: 248 },
  { label: 'سفارشات', value: 890 },
  { label: 'لغو شده', value: 34 },
  { label: 'خطاهای اعلان', value: 7 },
]

const navigation: Array<{ id: Tab; label: string; icon: string }> = [
  {
    id: 'overview',
    label: 'نمای کلی',
    icon: 'M3 11l9-8 9 8v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z',
  },
  {
    id: 'users',
    label: 'کاربران',
    icon: 'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75',
  },
  {
    id: 'sellers',
    label: 'فروشندگان',
    icon: 'M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2zM9 22V12h6v10',
  },
  {
    id: 'products',
    label: 'محصولات',
    icon: 'M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10',
  },
  {
    id: 'coupons',
    label: 'کوپنها',
    icon: 'M20 12a8 8 0 1 1-16 0 8 8 0 0 1 16 0zM12 8v8m-4-4h8',
  },
  {
    id: 'orders',
    label: 'سفارشات',
    icon: 'M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4zM3 6h18M16 10a4 4 0 0 1-8 0',
  },
]

const filteredRows = computed<Row[]>(() => {
  const term = searchQuery.value.trim().toLowerCase()
  let rows: Row[] = []
  if (activeTab.value === 'users') rows = users.value
  if (activeTab.value === 'sellers') rows = sellers.value
  if (activeTab.value === 'products') rows = products.value
  if (!term) return rows

  return rows.filter((row) => {
    if ('email' in row) {
      return (
        row.email.toLowerCase().includes(term) ||
        row.roles.join(' ').toLowerCase().includes(term)
      )
    }
    if ('shop_name' in row) {
      return (
        row.shop_name.toLowerCase().includes(term) ||
        row.name.toLowerCase().includes(term)
      )
    }
    return row.title.toLowerCase().includes(term)
  })
})

const pagedRows = computed<Row[]>(() => {
  const start = (currentPage.value - 1) * PAGE_SIZE
  return filteredRows.value.slice(start, start + PAGE_SIZE)
})

const totalPages = computed(() =>
  Math.max(1, Math.ceil(filteredRows.value.length / PAGE_SIZE)),
)

async function loadUsers(): Promise<void> {
  const result = await adminApi.listUsers()
  users.value = result.items
  stats.totalUsers = result.total
}

async function loadSellers(): Promise<void> {
  const result = await adminApi.listSellers()
  sellers.value = result.items
  stats.pendingSellers = result.items.filter(
    (seller) => seller.status === 'pending',
  ).length
}

async function loadProducts(): Promise<void> {
  const result = await adminApi.listProducts()
  products.value = result.items
  stats.totalProducts = result.total
}

async function loadCoupons(): Promise<void> {
  const result = await adminApi.listCoupons()
  coupons.value = result.items
}

async function load(): Promise<void> {
  loading.value = true
  error.value = null
  try {
    if (activeTab.value === 'users') await loadUsers()
    if (activeTab.value === 'sellers') await loadSellers()
    if (activeTab.value === 'products') await loadProducts()
    if (activeTab.value === 'coupons') await loadCoupons()
  } catch {
    error.value = 'اطلاعات مدیریتی در دسترس نیست.'
  } finally {
    loading.value = false
  }
}

async function refresh(): Promise<void> {
  await Promise.all([loadUsers(), loadSellers(), loadProducts()])
}

function select(tab: Tab): void {
  activeTab.value = tab
  searchQuery.value = ''
  currentPage.value = 1
  void load()
}

function nextPage(): void {
  if (currentPage.value < totalPages.value) currentPage.value += 1
}

function previousPage(): void {
  if (currentPage.value > 1) currentPage.value -= 1
}

async function approve(id: string): Promise<void> {
  error.value = null
  try {
    const updated = await adminApi.approveSeller(id)
    sellers.value = sellers.value.map((seller) =>
      seller.id === id ? updated : seller,
    )
    stats.pendingSellers = sellers.value.filter(
      (seller) => seller.status === 'pending',
    ).length
  } catch {
    error.value = 'تایید فروشنده ناموفق بود.'
  }
}

async function reject(id: string): Promise<void> {
  error.value = null
  if (!rejectReason.value.trim()) {
    error.value = 'لطفاً دلیل رد را وارد کنید.'
    return
  }
  try {
    const updated = await adminApi.rejectSeller(id, rejectReason.value.trim())
    sellers.value = sellers.value.map((seller) =>
      seller.id === id ? updated : seller,
    )
    rejectReason.value = ''
    stats.pendingSellers = sellers.value.filter(
      (seller) => seller.status === 'pending',
    ).length
  } catch {
    error.value = 'رد فروشنده ناموفق بود.'
  }
}

async function removeProduct(id: string): Promise<void> {
  error.value = null
  try {
    await adminApi.removeProduct(id)
    products.value = products.value.filter((product) => product.id !== id)
    stats.totalProducts = Math.max(0, stats.totalProducts - 1)
  } catch {
    error.value = 'حذف محصول ناموفق بود.'
  }
}

async function createCoupon(): Promise<void> {
  error.value = null
  if (!couponCode.value.trim() || !couponExpiry.value) {
    error.value = 'کد کوپن و تاریخ انقضا را وارد کنید.'
    return
  }
  // Only compare ISO values; slash formats are validated authoritatively by the API.
  if (
    /^\d{4}-\d{2}-\d{2}$/.test(couponExpiry.value) &&
    couponExpiry.value < minExpiryDate
  ) {
    error.value = 'تاریخ انقضا باید امروز یا آینده باشد.'
    return
  }
  try {
    const created = await adminApi.createCoupon({
      code: couponCode.value.trim(),
      discount_percentage: Number(couponPercentage.value),
      expiry_date: couponExpiry.value,
    })
    coupons.value.unshift(created)
    couponCode.value = ''
    couponPercentage.value = '10'
    couponExpiry.value = ''
  } catch (cause) {
    error.value = apiErrorMessage(cause, 'ایجاد کوپن ناموفق بود.')
  }
}

async function deactivateCoupon(id: string): Promise<void> {
  error.value = null
  try {
    const updated = await adminApi.deactivateCoupon(id)
    coupons.value = coupons.value.map((coupon) =>
      coupon.id === id ? updated : coupon,
    )
  } catch (cause) {
    error.value = apiErrorMessage(cause, 'غیرفعال کردن کوپن ناموفق بود.')
  }
}

onMounted(refresh)
</script>

<template>
  <div class="admin-shell">
    <aside class="admin-sidebar">
      <div class="admin-brand">
        <span class="admin-brand-mark">am</span>
        <div>
          <span class="card-badge">پنل مدیریت</span>
          <h2>مدیریت بازار</h2>
        </div>
      </div>
      <nav aria-label="منوی مدیریت">
        <button
          v-for="item in navigation"
          :key="item.id"
          type="button"
          :class="{ active: activeTab === item.id }"
          :data-test="`tab-${item.id}`"
          @click="select(item.id)"
        >
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" aria-hidden="true">
            <path
              :d="item.icon"
              stroke="currentColor"
              stroke-width="1.8"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>
          <span>{{ item.label }}</span>
        </button>
      </nav>
      <div class="admin-sidebar-note">
        <strong>راهنما</strong>
        <p>برای نمایش تمام آمارها، تب نمای کلی را انتخاب کنید.</p>
      </div>
    </aside>

    <main class="admin-content">
      <header class="admin-topbar">
        <div>
          <h1>{{ navigation.find((item) => item.id === activeTab)?.label }}</h1>
          <p>مدیریت و نظارت بر بازار لوازم جانبی موبایل</p>
        </div>
        <button type="button" class="admin-refresh" @click="refresh">بروزرسانی</button>
      </header>

      <section class="admin-stats" aria-label="آمار کلی">
        <article data-test="stat-card" class="stat-card stat-users">
          <span class="stat-label">کل کاربران</span>
          <strong>{{ stats.totalUsers.toLocaleString('fa-IR') }}</strong>
          <small>＋۱۲٪ نسبت به ماه قبل</small>
        </article>
        <article data-test="stat-card" class="stat-card stat-products">
          <span class="stat-label">کل محصولات</span>
          <strong>{{ stats.totalProducts.toLocaleString('fa-IR') }}</strong>
          <small>کاتالوگ فعال بازار</small>
        </article>
        <article data-test="stat-card" class="stat-card stat-sellers">
          <span class="stat-label">فروشندگان منتظر تایید</span>
          <strong>{{ stats.pendingSellers.toLocaleString('fa-IR') }}</strong>
          <small>نیاز به بررسی ادمین</small>
        </article>
        <article data-test="stat-card" class="stat-card stat-orders">
          <span class="stat-label">سفارشات</span>
          <strong>{{ stats.totalOrders.toLocaleString('fa-IR') }}</strong>
          <small>به زودی در دسترس</small>
        </article>
      </section>

      <p v-if="error" class="form-alert error" data-test="admin-error" role="alert">
        {{ error }}
      </p>
      <p v-else-if="loading && activeTab !== 'overview'" class="admin-loading">
        در حال بارگذاری…
      </p>

      <section v-if="activeTab === 'overview'" class="admin-panel" data-test="overview-panel">
        <h2>نمای کلی بازار</h2>
        <p>خلاصه‌ای از وضعیت کاربران، فروشندگان و محصولات بازار.</p>

        <div class="admin-stats admin-metrics">
          <article v-for="metric in operationalMetrics" :key="metric.label" class="stat-card" data-test="admin-metric">
            <span class="stat-label">{{ metric.label }}</span>
            <strong>{{ metric.value.toLocaleString('fa-IR') }}</strong>
            <small class="preview-badge">پیش نمایش</small>
          </article>
        </div>

        <div class="overview-grid">
          <article><h3>کاربران فعال</h3><p>{{ stats.totalUsers.toLocaleString('fa-IR') }}</p></article>
          <article><h3>محصولات فعال</h3><p>{{ stats.totalProducts.toLocaleString('fa-IR') }}</p></article>
        </div>

        <aside class="attention-panel" data-test="attention-panel">
          <h3>نیاز به اقدام</h3>
          <p>
            {{ stats.pendingSellers.toLocaleString('fa-IR') }} فروشنده در انتظار تایید هستند.
            درخواست‌ها را در تب <strong>تایید فروشنده</strong> بررسی کنید.
          </p>
          <button type="button" @click="select('sellers')">رفتن به تایید فروشنده</button>
          <small>تمام اقدامات مدیریتی در ثبت رویدادها (FR-ADM-004) ذخیره می‌شوند.</small>
        </aside>
      </section>

      <template
        v-else-if="
          activeTab === 'users' || activeTab === 'sellers' || activeTab === 'products'
        "
      >
        <section class="admin-panel">
          <div class="admin-toolbar">
            <div>
              <h2>{{ navigation.find((item) => item.id === activeTab)?.label }}</h2>
              <p>{{ filteredRows.length }} رکورد یافت شد</p>
            </div>
            <input
              v-model="searchQuery"
              class="admin-search"
              type="search"
              data-test="table-search"
              placeholder="جستجو در جدول…"
              aria-label="جستجو در جدول"
              @input="currentPage = 1"
            />
          </div>

          <div class="admin-table-wrap">
            <table class="admin-table">
              <thead>
                <tr v-if="activeTab === 'users'">
                  <th>ایمیل</th><th>نقش‌ها</th><th>وضعیت</th>
                </tr>
                <tr v-else-if="activeTab === 'sellers'">
                  <th>فروشگاه</th><th>نام</th><th>وضعیت</th><th>عملیات</th>
                </tr>
                <tr v-else>
                  <th>محصول</th><th>قیمت</th><th>موجودی</th><th>وضعیت</th><th>عملیات</th>
                </tr>
              </thead>
              <tbody>
                <template v-if="activeTab === 'users'">
                  <tr v-for="row in pagedRows" :key="row.id" data-test="table-row">
                    <td><strong>{{ (row as AdminUser).email }}</strong></td>
                    <td>{{ (row as AdminUser).roles.join('، ') }}</td>
                    <td><span class="badge">{{ (row as AdminUser).status }}</span></td>
                  </tr>
                </template>
                <template v-else-if="activeTab === 'sellers'">
                  <tr v-for="row in pagedRows" :key="row.id" data-test="table-row">
                    <td><strong>{{ (row as AdminSeller).shop_name }}</strong></td>
                    <td>{{ (row as AdminSeller).name }}</td>
                    <td><span class="badge">{{ (row as AdminSeller).status }}</span></td>
                    <td class="admin-row-actions">
                      <button
                        type="button"
                        class="approve"
                        data-test="approve-seller"
                        @click="approve(row.id)"
                      >
                        تایید
                      </button>
                      <button
                        type="button"
                        class="reject"
                        data-test="reject-seller"
                        @click="reject(row.id)"
                      >
                        رد
                      </button>
                    </td>
                  </tr>
                </template>
                <template v-else>
                  <tr v-for="row in pagedRows" :key="row.id" data-test="table-row">
                    <td><strong>{{ (row as AdminProduct).title }}</strong></td>
                    <td>{{ (row as AdminProduct).price }} {{ (row as AdminProduct).currency }}</td>
                    <td>{{ (row as AdminProduct).stock_quantity }}</td>
                    <td><span class="badge">{{ (row as AdminProduct).status }}</span></td>
                    <td class="admin-row-actions">
                      <button
                        type="button"
                        class="reject"
                        data-test="remove-product"
                        @click="removeProduct(row.id)"
                      >
                        حذف
                      </button>
                    </td>
                  </tr>
                </template>
              </tbody>
            </table>
            <p v-if="filteredRows.length === 0" class="admin-empty">رکوردی یافت نشد.</p>
          </div>

          <div v-if="activeTab === 'sellers'" class="admin-reject-box">
            <input
              v-model="rejectReason"
              data-test="reject-reason"
              placeholder="دلیل رد فروشنده"
              aria-label="دلیل رد"
            />
          </div>

          <footer class="admin-pagination">
            <button
              type="button"
              data-test="previous-page"
              :disabled="currentPage === 1"
              @click="previousPage"
            >
              صفحه قبل
            </button>
            <span>صفحه {{ currentPage }} از {{ totalPages }}</span>
            <button
              type="button"
              data-test="next-page"
              :disabled="currentPage >= totalPages"
              @click="nextPage"
            >
              صفحه بعد
            </button>
          </footer>
        </section>
      </template>

      <section v-else-if="activeTab === 'coupons'" class="admin-panel" data-test="coupons-panel">
        <h2>کدهای تخفیف</h2>
        <div class="admin-toolbar coupon-create">
          <input v-model="couponCode" data-test="coupon-code" placeholder="کد کوپن" aria-label="کد کوپن" />
          <input
            v-model="couponPercentage"
            data-test="coupon-percentage"
            type="number"
            min="1"
            max="100"
            aria-label="درصد تخفیف"
          />
          <input
            v-model="couponExpiry"
            data-test="coupon-expiry"
            type="date"
            :min="minExpiryDate"
            aria-label="تاریخ انقضا"
          />
          <button type="button" data-test="create-coupon" @click="createCoupon">
            ایجاد کوپن
          </button>
        </div>
        <div class="admin-table-wrap">
          <table class="admin-table">
            <thead>
              <tr><th>کد</th><th>تخفیف</th><th>انقضا</th><th>وضعیت</th><th>عملیات</th></tr>
            </thead>
            <tbody>
              <tr v-for="coupon in coupons" :key="coupon.id" data-test="coupon-row">
                <td><strong>{{ coupon.code }}</strong></td>
                <td>{{ coupon.discount_percentage }}٪</td>
                <td>{{ coupon.expiry_date }}</td>
                <td>
                  <span class="badge">{{ coupon.is_active ? 'فعال' : 'غیرفعال' }}</span>
                </td>
                <td class="admin-row-actions">
                  <button
                    v-if="coupon.is_active"
                    type="button"
                    class="reject"
                    data-test="deactivate-coupon"
                    @click="deactivateCoupon(coupon.id)"
                  >
                    غیرفعال
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
          <p v-if="coupons.length === 0" class="admin-empty">کوپنی یافت نشد.</p>
        </div>
      </section>

      <section v-else-if="activeTab === 'orders'" class="admin-panel" data-test="orders-panel">
        <h2>سفارشات</h2>
        <p data-test="orders-placeholder" class="admin-empty">
          مدیریت سفارشات به زودی در دسترس خواهد بود.
        </p>
      </section>
    </main>
  </div>
</template>
