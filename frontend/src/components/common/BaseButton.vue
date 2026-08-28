<script setup lang="ts">
import { LoaderCircle } from 'lucide-vue-next'

withDefaults(
  defineProps<{
    variant?: 'primary' | 'secondary' | 'ghost' | 'danger'
    size?: 'sm' | 'md'
    loading?: boolean
    disabled?: boolean
    type?: 'button' | 'submit' | 'reset'
  }>(),
  { variant: 'primary', size: 'md', loading: false, disabled: false, type: 'button' },
)
</script>

<template>
  <button
    :type="type"
    :disabled="disabled || loading"
    class="focus-ring inline-flex items-center justify-center gap-2 rounded-xl font-semibold transition disabled:opacity-55"
    :class="[
      size === 'sm' ? 'min-h-9 px-3 text-sm' : 'min-h-11 px-4 text-sm',
      variant === 'primary' && 'bg-brand-600 text-white shadow-sm hover:bg-brand-700',
      variant === 'secondary' && 'border border-gray-200 bg-white text-gray-700 hover:bg-gray-50',
      variant === 'ghost' && 'text-gray-600 hover:bg-gray-100 hover:text-gray-900',
      variant === 'danger' && 'bg-red-600 text-white hover:bg-red-700',
    ]"
  >
    <LoaderCircle v-if="loading" :size="16" class="animate-spin" />
    <slot />
  </button>
</template>
