<script setup lang="ts">
import { useToastStore } from '../../stores/toast'

const toast = useToastStore()
</script>

<template>
  <div class="toast-host" aria-live="polite">
    <div
      v-for="item in toast.items"
      :key="item.id"
      class="toast-item"
      :class="item.type"
      data-test="toast"
      role="status"
    >
      <span>{{ item.message }}</span>
      <button type="button" @click="toast.dismiss(item.id)">×</button>
    </div>
  </div>
</template>
