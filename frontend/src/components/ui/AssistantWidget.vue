<script setup lang="ts">
import { ref } from 'vue'

import { aiApi } from '../../modules/ai/api'

const open = ref(false)
const question = ref('')
const answer = ref<string | null>(null)
const busy = ref(false)

async function send(): Promise<void> {
  if (!question.value.trim() || busy.value) return
  busy.value = true
  try {
    const result = await aiApi.ask(question.value.trim())
    answer.value = result.answer ?? 'پاسخی یافت نشد.'
  } catch {
    answer.value = 'دستیار در حال حاضر در دسترس نیست.'
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="assistant-widget" data-test="assistant-widget">
    <button
      v-if="!open"
      type="button"
      class="assistant-fab"
      data-test="assistant-open"
      @click="open = true"
    >
      🤖 دستیار خرید
    </button>

    <section v-else class="assistant-panel">
      <header>
        <strong>دستیار خرید هوشمند</strong>
        <button type="button" @click="open = false">×</button>
      </header>
      <p v-if="answer" class="assistant-answer" data-test="assistant-answer">
        {{ answer }}
      </p>
      <p v-else class="assistant-hint">درباره محصولات بپرسید.</p>
      <div class="assistant-controls">
        <input
          v-model="question"
          data-test="assistant-input"
          aria-label="پیام به دستیار"
          placeholder="مثلاً: قاب گوشی موجود است؟"
        />
        <button type="button" data-test="assistant-send" :disabled="busy" @click="send">
          ارسال
        </button>
      </div>
    </section>
  </div>
</template>
