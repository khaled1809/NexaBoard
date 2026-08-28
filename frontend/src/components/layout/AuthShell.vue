<script setup lang="ts">
import { CheckCircle2, Sparkles } from 'lucide-vue-next'

defineProps<{ title: string; subtitle: string }>()
</script>

<template>
  <main class="grid min-h-screen lg:grid-cols-[1.05fr_0.95fr]">
    <section class="hidden overflow-hidden bg-gray-950 p-12 text-white lg:flex lg:flex-col lg:justify-between">
      <RouterLink :to="{ name: 'login' }" class="flex items-center gap-3">
        <span class="grid h-11 w-11 place-items-center rounded-2xl bg-brand-500 shadow-xl shadow-brand-500/30"><Sparkles :size="23" /></span>
        <span class="text-xl font-black tracking-tight">NexaBoard</span>
      </RouterLink>
      <div class="max-w-xl">
        <p class="text-sm font-bold uppercase tracking-[0.18em] text-brand-300">Une équipe, une vision claire</p>
        <h1 class="mt-5 text-5xl font-black leading-[1.05] tracking-[-0.045em]">Transformez vos projets en avancées visibles.</h1>
        <p class="mt-6 max-w-lg text-lg leading-8 text-gray-400">Planifiez, assignez et suivez chaque tâche dans un espace de travail conçu pour rester simple, même quand les projets deviennent ambitieux.</p>
        <ul class="mt-9 space-y-4 text-sm font-semibold text-gray-300">
          <li class="flex items-center gap-3"><CheckCircle2 :size="19" class="text-emerald-400" />Kanban collaboratif et progression automatique</li>
          <li class="flex items-center gap-3"><CheckCircle2 :size="19" class="text-emerald-400" />Rôles, commentaires et historique d'activité</li>
          <li class="flex items-center gap-3"><CheckCircle2 :size="19" class="text-emerald-400" />Dashboard synthétique pour piloter les échéances</li>
        </ul>
      </div>
      <p class="text-xs text-gray-500">Vue 3 · Django REST Framework · PostgreSQL</p>
    </section>

    <section class="flex items-center justify-center p-5 sm:p-10">
      <div class="w-full max-w-md">
        <RouterLink :to="{ name: 'login' }" class="mb-10 flex items-center gap-3 lg:hidden">
          <span class="grid h-10 w-10 place-items-center rounded-xl bg-brand-600 text-white"><Sparkles :size="20" /></span>
          <span class="text-xl font-black text-gray-950">NexaBoard</span>
        </RouterLink>
        <p class="text-sm font-black uppercase tracking-[0.16em] text-brand-600">Bienvenue</p>
        <h2 class="mt-3 text-3xl font-black tracking-[-0.035em] text-gray-950">{{ title }}</h2>
        <p class="mt-3 leading-7 text-gray-500">{{ subtitle }}</p>
        <div class="mt-8"><slot /></div>
      </div>
    </section>
  </main>
</template>
