import { ref, computed } from 'vue'

const token = ref(localStorage.getItem('token') || '')
const userId = ref(localStorage.getItem('userId') || '')
const username = ref(localStorage.getItem('username') || '')
const role = ref(localStorage.getItem('role') || '')

export function useAuth() {
  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => role.value === 'ADMIN')

  function setAuth(data) {
    token.value = data.token
    userId.value = String(data.userId)
    username.value = data.username
    role.value = data.role
    localStorage.setItem('token', data.token)
    localStorage.setItem('userId', String(data.userId))
    localStorage.setItem('username', data.username)
    localStorage.setItem('role', data.role)
  }

  function clearAuth() {
    token.value = ''
    userId.value = ''
    username.value = ''
    role.value = ''
    localStorage.clear()
  }

  function getToken() {
    return token.value || localStorage.getItem('token')
  }

  return {
    token,
    userId,
    username,
    role,
    isLoggedIn,
    isAdmin,
    setAuth,
    clearAuth,
    getToken,
  }
}
