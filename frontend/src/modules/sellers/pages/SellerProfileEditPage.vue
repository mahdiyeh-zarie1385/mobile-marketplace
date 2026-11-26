<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { mapAuthError } from '../../../core/errors'
import { sellerApi } from '../api'
import type { ContactInfo, SellerProfilePayload } from '../types'

const name = ref('')
const shopName = ref('')
const bio = ref('')
const email = ref('')
const phone = ref('')
const website = ref('')
const error = ref<string | null>(null)
const success = ref<string | null>(null)
const busy = ref(false)
const slug = ref<string | null>(null)
const hasExistingProfile = ref(false)

onMounted(async () => {
  try {
    const existing = await sellerApi.getMine()
    hasExistingProfile.value = true
    name.value = existing.name
    shopName.value = existing.shop_name
    bio.value = existing.bio
    email.value = existing.contact_info.email ?? ''
    phone.value = existing.contact_info.phone ?? ''
    website.value = existing.contact_info.website ?? ''
    slug.value = existing.slug
  } catch {
    hasExistingProfile.value = false
  }
})

async function submit(): Promise<void> {
  error.value = null
  success.value = null
  if (name.value.trim().length < 2) {
    error.value = 'Name must be at least 2 characters.'
    return
  }
  if (shopName.value.trim().length < 2) {
    error.value = 'Shop name must be at least 2 characters.'
    return
  }

  const contactInfo: ContactInfo = {}
  if (email.value.trim()) contactInfo.email = email.value.trim()
  if (phone.value.trim()) contactInfo.phone = phone.value.trim()
  if (website.value.trim()) contactInfo.website = website.value.trim()
  if (Object.keys(contactInfo).length === 0) {
    error.value = 'At least one contact method is required.'
    return
  }

  const payload: SellerProfilePayload = {
    name: name.value.trim(),
    shop_name: shopName.value.trim(),
    bio: bio.value,
    contact_info: contactInfo,
  }

  busy.value = true
  const wasExisting = hasExistingProfile.value
  try {
    const saved = wasExisting
      ? await sellerApi.update(payload)
      : await sellerApi.create(payload)
    slug.value = saved.slug
    hasExistingProfile.value = true
    success.value = wasExisting ? 'Profile updated.' : 'Profile created.'
  } catch (cause) {
    error.value = mapAuthError(cause)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <main>
    <h1>Seller profile</h1>
    <form @submit.prevent="submit">
      <div>
        <label for="name">Name</label>
        <input id="name" name="name" v-model="name" />
      </div>
      <div>
        <label for="shop_name">Shop name</label>
        <input id="shop_name" name="shop_name" v-model="shopName" />
      </div>
      <div>
        <label for="bio">Bio</label>
        <textarea id="bio" name="bio" v-model="bio"></textarea>
      </div>
      <fieldset>
        <legend>Public contact information</legend>
        <div>
          <label for="email">Email</label>
          <input id="email" name="email" type="email" v-model="email" />
        </div>
        <div>
          <label for="phone">Phone</label>
          <input id="phone" name="phone" v-model="phone" />
        </div>
        <div>
          <label for="website">Website</label>
          <input id="website" name="website" v-model="website" />
        </div>
      </fieldset>
      <p v-if="error" data-test="error" role="alert">{{ error }}</p>
      <p v-if="success" data-test="success">{{ success }}</p>
      <button type="submit" :disabled="busy">Save profile</button>
    </form>
    <RouterLink
      v-if="slug"
      data-test="storefront-link"
      :to="`/sellers/${slug}`"
    >
      View public storefront
    </RouterLink>
  </main>
</template>
