<script setup lang="ts">
import { ref } from 'vue'

import { authApi } from '@/api'
import { getApiErrorMessage } from '@/api/client'
import BaseButton from '@/components/common/BaseButton.vue'
import AuthShell from '@/components/layout/AuthShell.vue'

const email = ref('')
const loading = ref(false)
const message = ref('')
const error = ref('')

async function submit() {
  loading.value = true
  error.value = ''
  try {
    const response = await authApi.requestPasswordReset(email.value)
    message.value = response.message
  } catch (reason) {
    error.value = getApiErrorMessage(reason, "La demande n'a pas pu être envoyée.")
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <AuthShell title="Réinitialisez votre mot de passe" subtitle="Saisissez votre adresse e-mail. Vous recevrez un lien sécurisé si le compte existe.">
    <form class="space-y-5" @submit.prevent="submit">
      <p v-if="message" class="rounded-xl border border-emerald-100 bg-emerald-50 p-4 text-sm font-semibold text-emerald-700">{{ message }}</p>
      <p v-if="error" class="rounded-xl border border-red-100 bg-red-50 p-4 text-sm font-semibold text-red-700">{{ error }}</p>
      <label class="block space-y-2 text-sm font-bold text-gray-700">Adresse e-mail<input v-model.trim="email" type="email" required autocomplete="email" class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" /></label>
      <BaseButton type="submit" :loading="loading" class="w-full">Envoyer le lien</BaseButton>
      <p class="text-center"><RouterLink :to="{ name: 'login' }" class="text-sm font-bold text-brand-700">Retour à la connexion</RouterLink></p>
    </form>
  </AuthShell>
</template>
