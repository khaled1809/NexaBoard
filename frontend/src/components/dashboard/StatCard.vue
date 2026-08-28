<script setup lang="ts">
import { ArrowUpRight } from 'lucide-vue-next'
import type { Component } from 'vue'

withDefaults(
  defineProps<{
    label: string
    value: number | string
    detail: string
    icon: Component
    tone?: 'brand' | 'green' | 'amber' | 'red'
  }>(),
  { tone: 'brand' },
)
</script>

<template>
  <article class="group rounded-2xl border border-gray-100 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:shadow-md">
    <div class="flex items-start justify-between gap-4">
      <div>
        <p class="text-sm font-semibold text-gray-500">{{ label }}</p>
        <p class="mt-3 text-3xl font-black tracking-tight text-gray-950">{{ value }}</p>
      </div>
      <span
        class="grid h-11 w-11 place-items-center rounded-2xl"
        :class="{
          'bg-brand-50 text-brand-700': tone === 'brand',
          'bg-emerald-50 text-emerald-700': tone === 'green',
          'bg-amber-50 text-amber-700': tone === 'amber',
          'bg-red-50 text-red-700': tone === 'red',
        }"
      >
        <component :is="icon" :size="21" />
      </span>
    </div>
    <div class="mt-5 flex items-center gap-1.5 text-xs font-semibold text-gray-400">
      <ArrowUpRight :size="14" />
      {{ detail }}
    </div>
  </article>
</template>
