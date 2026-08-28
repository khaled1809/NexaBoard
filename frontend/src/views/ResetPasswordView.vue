<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { authApi } from '@/api'
import { getApiErrorMessage } from '@/api/client'
import BaseButton from '@/components/common/BaseButton.vue'
import AuthShell from '@/components/layout/AuthShell.vue'

const route = useRoute()
const router = useRouter()
const password = ref('')
const confirmation = ref('')
const loading = ref(false)
const error = ref('')

async function submit() {
  error.value = ''
  if (password.value !== confirmation.value) {
    error.value = 'Les mots de passe ne correspondent pas.'
    return
  }
  const uid = typeof route.query.uid === 'string' ? route.query.uid : ''
  const token = typeof route.query.token === 'string' ? route.query.token : ''
  if (!uid || !token) {
    error.value = 'Le lien de réinitialisation est incomplet.'
    return
  }
  loading.value = true
  try {
    await authApi.confirmPasswordReset({ uid, token, new_password: password.value })
    await router.push({ name: 'login', query: { reset: 'success' } })
  } catch (reason) {
    error.value = getApiErrorMessage(reason, 'Le lien est invalide ou expiré.')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <AuthShell title="Choisissez un nouveau mot de passe" subtitle="Utilisez au moins huit caractères et évitez les mots de passe trop courants.">
    <form class="space-y-5" @submit.prevent="submit">
      <p v-if="error" class="rounded-xl border border-red-100 bg-red-50 p-4 text-sm font-semibold text-red-700">{{ error }}</p>
      <label class="block space-y-2 text-sm font-bold text-gray-700">Nouveau mot de passe<input v-model="password" type="password" required minlength="8" autocomplete="new-password" class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" /></label>
      <label class="block space-y-2 text-sm font-bold text-gray-700">Confirmation<input v-model="confirmation" type="password" required minlength="8" autocomplete="new-password" class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" /></label>
      <BaseButton type="submit" :loading="loading" class="w-full">Mettre à jour le mot de passe</BaseButton>
    </form>
  </AuthShell>
</template>
