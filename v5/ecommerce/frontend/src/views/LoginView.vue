<template>
  <div class="flex items-center justify-center min-h-[calc(100vh-16rem)] p-4">
    <div class="bg-white rounded-xl shadow-2xl p-8 max-w-md w-full animate-fade-in-down">
      <h1 class="text-4xl font-extrabold text-center text-gray-800 mb-8">تسجيل الدخول</h1>
      
      <!-- Message display via Pinia store -->
      <div v-if="messageStore.isVisible" :class="{'bg-red-100 border-red-400 text-red-700': messageStore.type === 'error', 'bg-green-100 border-green-400 text-green-700': messageStore.type === 'success'}"
           class="border px-4 py-3 rounded relative mb-6 text-center" role="alert">
        <span class="block sm:inline">{{ messageStore.text }}</span>
      </div>

      <form @submit.prevent="login" class="space-y-6">
        <div>
          <label for="email" class="block text-lg font-medium text-gray-700 mb-2">البريد الإلكتروني:</label>
          <input type="email" id="email" v-model="email" required
                 class="w-full px-5 py-3 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 text-lg">
        </div>
        
        <div>
          <label for="password" class="block text-lg font-medium text-gray-700 mb-2">كلمة المرور:</label>
          <input type="password" id="password" v-model="password" required
                 class="w-full px-5 py-3 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 text-lg">
        </div>
        
        <button type="submit" :disabled="loading"
                class="w-full bg-blue-600 text-white py-3 rounded-lg text-xl font-bold hover:bg-blue-700 transition duration-300 shadow-md flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed">
          <span v-if="loading" class="animate-spin rounded-full h-7 w-7 border-b-2 border-white ml-2"></span>
          <span v-else>تسجيل الدخول</span>
        </button>
      </form>
      
      <div class="text-center mt-6">
        <p class="text-gray-600 text-lg">
          ليس لديك حساب؟
          <router-link to="/register" class="text-blue-600 hover:text-blue-800 font-semibold transition duration-300">
            إنشاء حساب جديد
          </router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useMessageStore } from '@/stores/message'


const router = useRouter()
const userStore = useUserStore()
const messageStore = useMessageStore()

const email = ref('')
const password = ref('')
const loading = ref(false)

const login = async () => {
  loading.value = true
  messageStore.clearMessage()
  try {
    const response = await fetch('/api/login', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ email: email.value, password: password.value })
    })

    const data = await response.json()

    if (response.ok) {
      userStore.login(data.token, data.user)
      messageStore.showMessage(data.message, 'success')
      router.push('/')
    } else {
      messageStore.showMessage(data.message || 'فشل تسجيل الدخول. يرجى التحقق من بياناتك.', 'error')
    }
  } catch (error) {
    console.error('Login error:', error)
    messageStore.showMessage('حدث خطأ في الاتصال بالخادم. يرجى المحاولة لاحقاً.', 'error')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
@keyframes fadeInDown {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fade-in-down {
  animation: fadeInDown 0.6s ease-out forwards;
}
</style>
