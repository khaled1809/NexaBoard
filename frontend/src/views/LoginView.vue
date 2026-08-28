<script setup lang="ts">
import { LockKeyhole, Mail } from 'lucide-vue-next'
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import BaseButton from '@/components/common/BaseButton.vue'
import AuthShell from '@/components/layout/AuthShell.vue'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const form = reactive({ email: 'manager@nexaboard.local', password: 'Manager123!' })
const error = ref('')

async function submit() {
  error.value = ''
  try {
    await auth.login(form.email, form.password)
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/'
    await router.push(redirect)
  } catch (reason) {
    error.value = reason instanceof Error ? reason.message : 'Connexion impossible.'
  }
}
</script>

<template>
  <AuthShell title="Connectez-vous à votre espace" subtitle="Retrouvez vos projets, vos priorités et les prochaines échéances de votre équipe.">
    <form class="space-y-5" @submit.prevent="submit">
      <p v-if="error" class="rounded-xl border border-red-100 bg-red-50 p-3 text-sm font-semibold text-red-700">{{ error }}</p>
      <label class="block space-y-2 text-sm font-bold text-gray-700">
        Adresse e-mail
        <span class="relative block"><Mail :size="18" class="pointer-events-none absolute left-3.5 top-3.5 text-gray-400" /><input v-model.trim="form.email" type="email" required autocomplete="email" class="focus-ring w-full rounded-xl border border-gray-200 bg-white py-3 pl-11 pr-4 font-normal" /></span>
      </label>
      <label class="block space-y-2 text-sm font-bold text-gray-700">
        Mot de passe
        <span class="relative block"><LockKeyhole :size="18" class="pointer-events-none absolute left-3.5 top-3.5 text-gray-400" /><input v-model="form.password" type="password" required autocomplete="current-password" class="focus-ring w-full rounded-xl border border-gray-200 bg-white py-3 pl-11 pr-4 font-normal" /></span>
      </label>
      <div class="flex items-center justify-end"><RouterLink :to="{ name: 'forgot-password' }" class="text-sm font-bold text-brand-700 hover:text-brand-800">Mot de passe oublié ?</RouterLink></div>
      <BaseButton type="submit" :loading="auth.loading" class="w-full">Se connecter</BaseButton>
      <p class="text-center text-sm text-gray-500">Pas encore de compte ? <RouterLink :to="{ name: 'register' }" class="font-bold text-brand-700">Créer un compte</RouterLink></p>
      <div class="rounded-xl bg-gray-100 p-3 text-xs leading-5 text-gray-500"><strong class="text-gray-700">Compte de démonstration :</strong> manager@nexaboard.local / Manager123!</div>
    </form>
  </AuthShell>
</template>
