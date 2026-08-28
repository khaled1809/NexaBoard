<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'

import BaseButton from '@/components/common/BaseButton.vue'
import AuthShell from '@/components/layout/AuthShell.vue'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const auth = useAuthStore()
const form = reactive({ first_name: '', last_name: '', email: '', password: '', confirmation: '' })
const error = ref('')

async function submit() {
  error.value = ''
  if (form.password !== form.confirmation) {
    error.value = 'Les mots de passe ne correspondent pas.'
    return
  }
  try {
    await auth.register({ first_name: form.first_name, last_name: form.last_name, email: form.email, password: form.password })
    await router.push({ name: 'dashboard' })
  } catch (reason) {
    error.value = reason instanceof Error ? reason.message : "L'inscription a échoué."
  }
}
</script>

<template>
  <AuthShell title="Créez votre compte" subtitle="Rejoignez votre équipe et commencez à transformer les objectifs en tâches concrètes.">
    <form class="space-y-4" @submit.prevent="submit">
      <p v-if="error" class="rounded-xl border border-red-100 bg-red-50 p-3 text-sm font-semibold text-red-700">{{ error }}</p>
      <div class="grid grid-cols-2 gap-3">
        <label class="space-y-2 text-sm font-bold text-gray-700">Prénom<input v-model.trim="form.first_name" required autocomplete="given-name" class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" /></label>
        <label class="space-y-2 text-sm font-bold text-gray-700">Nom<input v-model.trim="form.last_name" required autocomplete="family-name" class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" /></label>
      </div>
      <label class="block space-y-2 text-sm font-bold text-gray-700">Adresse e-mail<input v-model.trim="form.email" type="email" required autocomplete="email" class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" /></label>
      <label class="block space-y-2 text-sm font-bold text-gray-700">Mot de passe<input v-model="form.password" type="password" required minlength="8" autocomplete="new-password" class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" /></label>
      <label class="block space-y-2 text-sm font-bold text-gray-700">Confirmation<input v-model="form.confirmation" type="password" required minlength="8" autocomplete="new-password" class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" /></label>
      <BaseButton type="submit" :loading="auth.loading" class="w-full">Créer mon compte</BaseButton>
      <p class="text-center text-sm text-gray-500">Déjà inscrit ? <RouterLink :to="{ name: 'login' }" class="font-bold text-brand-700">Se connecter</RouterLink></p>
    </form>
  </AuthShell>
</template>
