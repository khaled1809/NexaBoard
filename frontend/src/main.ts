import { createPinia } from 'pinia'
import { createApp } from 'vue'

import App from './App.vue'
import router from './router'
import { useAuthStore } from './stores/auth'
import './assets/main.css'

const pinia = createPinia()
const app = createApp(App)
app.use(pinia)
app.use(router)

window.addEventListener('auth:expired', () => {
  const auth = useAuthStore(pinia)
  auth.clearSession()
  void router.push({ name: 'login' })
})

window.addEventListener('auth:refreshed', (event) => {
  const auth = useAuthStore(pinia)
  const detail = (event as CustomEvent).detail
  if (detail?.user) auth.user = detail.user
})

app.mount('#app')
