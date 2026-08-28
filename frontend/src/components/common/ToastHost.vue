<script setup lang="ts">
import { CheckCircle2, Info, X, XCircle } from 'lucide-vue-next'

import { useUiStore } from '@/stores/ui'

const ui = useUiStore()
</script>

<template>
  <div class="pointer-events-none fixed right-4 top-4 z-[70] flex w-[min(380px,calc(100vw-2rem))] flex-col gap-3">
    <TransitionGroup name="page">
      <article
        v-for="toast in ui.toasts"
        :key="toast.id"
        class="pointer-events-auto flex gap-3 rounded-2xl border border-gray-100 bg-white p-4 shadow-xl"
      >
        <CheckCircle2 v-if="toast.tone === 'success'" :size="20" class="mt-0.5 shrink-0 text-emerald-600" />
        <XCircle v-else-if="toast.tone === 'error'" :size="20" class="mt-0.5 shrink-0 text-red-600" />
        <Info v-else :size="20" class="mt-0.5 shrink-0 text-blue-600" />
        <div class="min-w-0 flex-1">
          <p class="text-sm font-bold text-gray-900">{{ toast.title }}</p>
          <p v-if="toast.message" class="mt-1 text-sm text-gray-500">{{ toast.message }}</p>
        </div>
        <button class="rounded-lg p-1 text-gray-400 hover:bg-gray-100" @click="ui.dismiss(toast.id)"><X :size="16" /></button>
      </article>
    </TransitionGroup>
  </div>
</template>
