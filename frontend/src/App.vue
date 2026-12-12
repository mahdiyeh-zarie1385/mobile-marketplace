<script setup lang="ts">
import AppNavbar from './components/layout/AppNavbar.vue'
import AssistantWidget from './components/ui/AssistantWidget.vue'
import ToastHost from './components/ui/ToastHost.vue'
import { RouterView } from 'vue-router'
</script>

<template>
  <AppNavbar />
  <RouterView />
  <ToastHost />
  <AssistantWidget />
</template>
