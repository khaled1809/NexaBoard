<script setup lang="ts">
import { Camera, Mail, Save, ShieldCheck } from 'lucide-vue-next'
import { reactive, watch } from 'vue'

import { getApiErrorMessage } from '@/api/client'
import BaseButton from '@/components/common/BaseButton.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import UserAvatar from '@/components/common/UserAvatar.vue'
import { useAuthStore } from '@/stores/auth'
import { useUiStore } from '@/stores/ui'
import { formatDate, roleLabels } from '@/utils/format'

const auth = useAuthStore()
const ui = useUiStore()
const form = reactive({ first_name: '', last_name: '', job_title: '', avatar_url: '' })

watch(
  () => auth.user,
  (user) => {
    if (user) Object.assign(form, { first_name: user.first_name, last_name: user.last_name, job_title: user.job_title, avatar_url: user.avatar_url })
  },
  { immediate: true },
)

async function save() {
  try {
    await auth.updateProfile({ ...form })
    ui.notify('Profil enregistré')
  } catch (error) {
    ui.notify('Enregistrement impossible', 'error', getApiErrorMessage(error))
  }
}
</script>

<template>
  <div class="mx-auto max-w-5xl space-y-7">
    <section><p class="text-sm font-bold text-brand-700">Paramètres personnels</p><h2 class="mt-2 text-3xl font-black tracking-[-0.04em] text-gray-950">Présentez un profil clair à votre équipe.</h2><p class="mt-2 text-sm leading-6 text-gray-500">Ces informations sont visibles dans les projets, les tâches et les commentaires.</p></section>

    <section class="grid gap-6 lg:grid-cols-[300px_1fr]">
      <aside class="h-fit rounded-2xl border border-gray-100 bg-white p-6 text-center shadow-sm">
        <UserAvatar :name="auth.user?.name ?? ''" :avatar-url="form.avatar_url" size="lg" />
        <h3 class="mt-4 text-lg font-black text-gray-950">{{ auth.user?.name }}</h3>
        <p class="mt-1 text-sm text-gray-500">{{ form.job_title || 'Fonction non renseignée' }}</p>
        <div class="mt-4"><StatusBadge v-if="auth.user" :label="roleLabels[auth.user.role]" :tone="auth.user.role === 'ADMIN' ? 'red' : auth.user.role === 'MANAGER' ? 'purple' : 'gray'" /></div>
        <div class="mt-6 space-y-3 border-t border-gray-100 pt-5 text-left text-xs text-gray-500"><p class="flex items-center gap-2"><Mail :size="15" />{{ auth.user?.email }}</p><p class="flex items-center gap-2"><ShieldCheck :size="15" />Compte créé le {{ formatDate(auth.user?.date_joined?.slice(0, 10)) }}</p></div>
      </aside>

      <form class="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm" @submit.prevent="save">
        <div class="flex items-center gap-3"><span class="rounded-xl bg-brand-50 p-2.5 text-brand-700"><Camera :size="20" /></span><div><h3 class="text-lg font-black text-gray-950">Informations du profil</h3><p class="text-sm text-gray-500">Mettez à jour votre identité professionnelle.</p></div></div>
        <div class="mt-7 grid gap-5 sm:grid-cols-2">
          <label class="space-y-2 text-sm font-bold text-gray-700">Prénom<input v-model.trim="form.first_name" required class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" /></label>
          <label class="space-y-2 text-sm font-bold text-gray-700">Nom<input v-model.trim="form.last_name" required class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" /></label>
          <label class="space-y-2 text-sm font-bold text-gray-700 sm:col-span-2">Fonction<input v-model.trim="form.job_title" maxlength="120" class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" placeholder="Ex. Product Manager" /></label>
          <label class="space-y-2 text-sm font-bold text-gray-700 sm:col-span-2">URL de l'avatar<input v-model.trim="form.avatar_url" type="url" class="focus-ring w-full rounded-xl border border-gray-200 px-3.5 py-3 font-normal" placeholder="https://…" /></label>
        </div>
        <div class="mt-7 flex justify-end border-t border-gray-100 pt-5"><BaseButton type="submit"><Save :size="16" />Enregistrer</BaseButton></div>
      </form>
    </section>
  </div>
</template>
