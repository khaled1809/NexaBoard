<script setup lang="ts">
import { Compass } from 'lucide-vue-next'

</script>

<template>
  <main class="grid min-h-screen place-items-center bg-gray-950 p-6 text-center text-white">
    <div><span class="mx-auto grid h-16 w-16 place-items-center rounded-2xl bg-white/10 text-brand-300"><Compass :size="32" /></span><p class="mt-8 text-sm font-bold uppercase tracking-[0.2em] text-brand-300">Erreur 404</p><h1 class="mt-3 text-4xl font-black">Cette page n'existe pas.</h1><p class="mx-auto mt-4 max-w-lg text-gray-400">Le lien est peut-être ancien ou l'adresse contient une erreur.</p><RouterLink :to="{ name: 'dashboard' }" class="focus-ring mt-8 inline-flex min-h-11 items-center justify-center rounded-xl bg-brand-600 px-4 text-sm font-semibold text-white shadow-sm transition hover:bg-brand-700">Retour au tableau de bord</RouterLink></div>
  </main>
</template>
