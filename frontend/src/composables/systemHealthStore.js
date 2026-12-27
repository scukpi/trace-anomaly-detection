import { ref } from 'vue'
import { healthApi } from '../api'

export const health = ref({
  ready: false,
  backend: 'unknown',
  ai: { status: 'unknown', modelLoaded: false },
})

export const healthLoading = ref(false)
let timer = null

export async function checkHealth() {
  healthLoading.value = true
  try {
    const res = await healthApi.check()
    health.value = res.data || health.value
  } catch {
    health.value = {
      ready: false,
      backend: 'down',
      ai: { status: 'down', modelLoaded: false },
    }
  } finally {
    healthLoading.value = false
  }
}

export function startHealthPolling(intervalMs = 15000) {
  if (timer) return
  checkHealth()
  timer = setInterval(checkHealth, intervalMs)
}

export function stopHealthPolling() {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

export function useSystemHealth() {
  return { health, loading: healthLoading, check: checkHealth }
}
