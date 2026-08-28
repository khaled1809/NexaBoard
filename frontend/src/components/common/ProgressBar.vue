<script setup lang="ts">
withDefaults(defineProps<{ value: number; showLabel?: boolean; color?: string }>(), {
  showLabel: true,
  color: '#6c5ce7',
})
</script>

<template>
  <div class="w-full">
    <div v-if="showLabel" class="mb-2 flex items-center justify-between text-xs font-semibold text-gray-500">
      <span>Progression</span>
      <span>{{ Math.min(100, Math.max(0, value)) }}%</span>
    </div>
    <div class="h-2 overflow-hidden rounded-full bg-gray-100">
      <div
        class="h-full rounded-full transition-[width] duration-500"
        :style="{ width: `${Math.min(100, Math.max(0, value))}%`, backgroundColor: color }"
      />
    </div>
  </div>
</template>
