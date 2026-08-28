<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(defineProps<{ name: string; avatarUrl?: string; size?: 'sm' | 'md' | 'lg' }>(), {
  avatarUrl: '',
  size: 'md',
})

const initials = computed(() =>
  props.name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join(''),
)
</script>

<template>
  <span
    class="inline-flex shrink-0 items-center justify-center overflow-hidden rounded-full bg-brand-100 font-bold text-brand-700 ring-2 ring-white"
    :class="{ 'h-8 w-8 text-xs': size === 'sm', 'h-10 w-10 text-sm': size === 'md', 'h-14 w-14 text-lg': size === 'lg' }"
  >
    <img v-if="avatarUrl" :src="avatarUrl" :alt="name" class="h-full w-full object-cover" />
    <span v-else>{{ initials || '?' }}</span>
  </span>
</template>
