<script setup lang="ts">
withDefaults(defineProps<{ lines?: number }>(), { lines: 3 })
</script>

<template>
  <div class="skeleton-card skeleton-shimmer" data-test="skeleton-card" aria-hidden="true">
    <div class="skeleton-block skeleton-image"></div>
    <div class="skeleton-block skeleton-title"></div>
    <div v-for="line in lines" :key="line" class="skeleton-block skeleton-line"></div>
  </div>
</template>
