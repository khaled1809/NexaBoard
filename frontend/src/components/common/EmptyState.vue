<script setup lang="ts">
import { FolderOpen } from 'lucide-vue-next'

defineProps<{ title: string; description: string }>()
</script>

<template>
  <div class="flex min-h-56 flex-col items-center justify-center rounded-2xl border border-dashed border-gray-200 bg-white p-8 text-center">
    <span class="mb-4 rounded-2xl bg-gray-100 p-3 text-gray-500"><FolderOpen :size="26" /></span>
    <h3 class="font-bold text-gray-900">{{ title }}</h3>
    <p class="mt-2 max-w-md text-sm leading-6 text-gray-500">{{ description }}</p>
    <div class="mt-5"><slot /></div>
  </div>
</template>
