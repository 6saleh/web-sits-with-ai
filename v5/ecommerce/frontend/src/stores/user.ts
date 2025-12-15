import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

interface UserData {
  id: string;
  name: string;
  email: string;
  is_admin: boolean;
}

export const useUserStore = defineStore('user', () => {
  const token = ref<string | null>(null)
  const user = ref<UserData | null>(null)

  const isAuthenticated = computed(() => token.value !== null)
  const isAdmin = computed(() => user.value?.is_admin || false)

  function login(newToken: string, userData: UserData) {
    token.value = newToken
    user.value = userData
    localStorage.setItem('user_token', newToken)
    localStorage.setItem('user_data', JSON.stringify(userData))
  }

  function logout() {
    token.value = null
    user.value = null
    localStorage.removeItem('user_token')
    localStorage.removeItem('user_data')
  }

  function loadUserFromLocalStorage() {
    const storedToken = localStorage.getItem('user_token')
    const storedUserData = localStorage.getItem('user_data')
    if (storedToken && storedUserData) {
      try {
        token.value = storedToken
        user.value = JSON.parse(storedUserData)
      } catch (e) {
        console.error("Failed to parse user data from localStorage:", e)
        logout()
      }
    }
  }

  return {
    token,
    user,
    isAuthenticated,
    isAdmin,
    login,
    logout,
    loadUserFromLocalStorage
  }
})
