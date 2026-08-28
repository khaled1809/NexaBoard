<script setup lang="ts">
import { X } from 'lucide-vue-next'
import { onBeforeUnmount, onMounted } from 'vue'

const props = withDefaults(
  defineProps<{
    open: boolean
    title: string
    description?: string
    size?: 'sm' | 'md' | 'lg' | 'xl'
  }>(),
  { description: '', size: 'md' },
)

const emit = defineEmits<{ close: [] }>()

function onKeydown(event: KeyboardEvent) {
  if (props.open && event.key === 'Escape') emit('close')
}

onMounted(() => window.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <Teleport to="body">
    <Transition name="page">
      <div v-if="open" class="fixed inset-0 z-50 flex items-center justify-center p-4" role="dialog" aria-modal="true">
        <button class="absolute inset-0 cursor-default bg-gray-950/45 backdrop-blur-[2px]" aria-label="Fermer" @click="emit('close')" />
        <section
          class="relative max-h-[92vh] w-full overflow-hidden rounded-2xl border border-white/50 bg-white shadow-2xl"
          :class="{ 'max-w-md': size === 'sm', 'max-w-xl': size === 'md', 'max-w-3xl': size === 'lg', 'max-w-5xl': size === 'xl' }"
        >
          <header class="flex items-start justify-between gap-4 border-b border-gray-100 px-6 py-5">
            <div>
              <h2 class="text-lg font-bold text-gray-950">{{ title }}</h2>
              <p v-if="description" class="mt-1 text-sm text-gray-500">{{ description }}</p>
            </div>
            <button class="focus-ring rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-700" @click="emit('close')">
              <X :size="18" />
            </button>
          </header>
          <div class="max-h-[calc(92vh-82px)] overflow-y-auto px-6 py-5 scrollbar-thin">
            <slot />
          </div>
        </section>
      </div>
    </Transition>
  </Teleport>
</template>
