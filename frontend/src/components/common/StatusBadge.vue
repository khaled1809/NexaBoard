<script setup lang="ts">
withDefaults(defineProps<{ label: string; tone?: 'gray' | 'blue' | 'green' | 'amber' | 'red' | 'purple' }>(), {
  tone: 'gray',
})
</script>

<template>
  <span
    class="inline-flex items-center rounded-full px-2.5 py-1 text-xs font-bold"
    :class="{
      'bg-gray-100 text-gray-600': tone === 'gray',
      'bg-blue-50 text-blue-700': tone === 'blue',
      'bg-emerald-50 text-emerald-700': tone === 'green',
      'bg-amber-50 text-amber-700': tone === 'amber',
      'bg-red-50 text-red-700': tone === 'red',
      'bg-purple-50 text-purple-700': tone === 'purple',
    }"
  >
    {{ label }}
  </span>
</template>
