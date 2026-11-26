<script setup lang="ts">
import { useAuthStore } from '../../../stores/auth'

const store = useAuthStore()
</script>

<template>
  <main>
    <h1>Your profile</h1>
    <p v-if="store.user">{{ store.user.email }}</p>
    <p v-else>No profile loaded.</p>
    <button type="button" @click="store.logout()">Sign out</button>
  </main>
</template>
