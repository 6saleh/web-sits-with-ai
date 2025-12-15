<template>
  <div class="min-h-screen bg-gray-100 font-sans text-gray-800 antialiased" dir="rtl">
    <header class="bg-gradient-to-r from-blue-700 to-blue-500 text-white shadow-lg sticky top-0 z-50">
      <nav class="container mx-auto p-4 flex justify-between items-center flex-wrap">
        <router-link to="/" class="text-3xl font-bold flex items-center">
          <img src="/logo.png" alt="متجرنا" class="h-10 ml-2 rounded-full shadow-md">
          متجرنا
        </router-link>
        <div class="hidden md:flex space-x-6 text-lg">
          <router-link to="/" class="hover:text-blue-200 transition duration-300">الرئيسية</router-link>
          <router-link to="/products" class="hover:text-blue-200 transition duration-300">المنتجات</router-link>
          <router-link to="/cart" class="relative hover:text-blue-200 transition duration-300">
            <i class="fas fa-shopping-cart ml-1"></i> السلة
            <span v-if="cartStore.itemCount > 0" class="absolute -top-2 -right-2 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">
              {{ cartStore.itemCount }}
            </span>
          </router-link>
          <router-link to="/login" v-if="!userStore.isAuthenticated" class="hover:text-blue-200 transition duration-300">تسجيل الدخول</router-link>
          <router-link to="/register" v-if="!userStore.isAuthenticated" class="hover:text-blue-200 transition duration-300">إنشاء حساب</router-link>
          <button @click="logout" v-if="userStore.isAuthenticated" class="hover:text-blue-200 transition duration-300 focus:outline-none">تسجيل الخروج</button>
          <router-link to="/admin" v-if="userStore.isAdmin" class="hover:text-blue-200 transition duration-300">لوحة التحكم</router-link>
        </div>

        <!-- Mobile Menu Button -->
        <button @click="toggleMobileMenu" class="md:hidden text-white text-2xl focus:outline-none">
          <i :class="{'fa-bars': !isMobileMenuOpen, 'fa-times': isMobileMenuOpen}" class="fas"></i>
        </button>
      </nav>

      <!-- Mobile Menu -->
      <div v-if="isMobileMenuOpen" class="md:hidden bg-blue-800 pb-4">
        <router-link to="/" class="block py-2 px-4 text-white hover:bg-blue-700" @click="toggleMobileMenu">الرئيسية</router-link>
        <router-link to="/products" class="block py-2 px-4 text-white hover:bg-blue-700" @click="toggleMobileMenu">المنتجات</router-link>
        <router-link to="/cart" class="block py-2 px-4 text-white hover:bg-blue-700" @click="toggleMobileMenu">
          السلة ({{ cartStore.itemCount }})
        </router-link>
        <router-link to="/login" v-if="!userStore.isAuthenticated" class="block py-2 px-4 text-white hover:bg-blue-700" @click="toggleMobileMenu">تسجيل الدخول</router-link>
        <router-link to="/register" v-if="!userStore.isAuthenticated" class="block py-2 px-4 text-white hover:bg-blue-700" @click="toggleMobileMenu">إنشاء حساب</router-link>
        <button @click="logoutAndCloseMenu" v-if="userStore.isAuthenticated" class="block w-full text-right py-2 px-4 text-white hover:bg-blue-700">تسجيل الخروج</button>
        <router-link to="/admin" v-if="userStore.isAdmin" class="block py-2 px-4 text-white hover:bg-blue-700" @click="toggleMobileMenu">لوحة التحكم</router-link>
      </div>
    </header>

    <main class="container mx-auto p-4 flex-grow">
      <router-view />
    </main>

    <footer class="bg-gray-900 text-white py-8 text-center mt-auto">
      <div class="container mx-auto px-4">
        <div class="flex justify-center space-x-8 mb-4">
          <a href="#" class="hover:text-blue-400 transition duration-300">من نحن</a>
          <a href="#" class="hover:text-blue-400 transition duration-300">اتصل بنا</a>
          <a href="#" class="hover:text-blue-400 transition duration-300">الشروط والأحكام</a>
          <a href="#" class="hover:text-blue-400 transition duration-300">سياسة الخصوصية</a>
        </div>
        <p class="text-gray-400">&copy; 2023 متجر إلكتروني. جميع الحقوق محفوظة.</p>
      </div>
    </footer>

    <!-- Global Message Modal (replaces alerts) -->
    <div v-if="messageStore.isVisible" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-[9999] p-4 animate-fade-in">
      <div class="bg-white rounded-xl shadow-2xl p-8 max-w-sm w-full relative text-center"
           :class="{'border-green-500 border-2': messageStore.type === 'success', 'border-red-500 border-2': messageStore.type === 'error'}">
        <h2 :class="{'text-green-700': messageStore.type === 'success', 'text-red-700': messageStore.type === 'error'}" class="text-2xl font-bold mb-4">
          {{ messageStore.type === 'success' ? 'نجاح!' : (messageStore.type === 'error' ? 'خطأ!' : 'تنبيه!') }}
        </h2>
        <p class="text-gray-700 mb-6">{{ messageStore.text }}</p>
        <button @click="messageStore.clearMessage()" class="bg-blue-600 text-white py-2 px-6 rounded-lg hover:bg-blue-700 transition duration-300">
          حسناً
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useCartStore } from '@/stores/cart'
import { useMessageStore } from '@/stores/message'

const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()
const messageStore = useMessageStore()

const isMobileMenuOpen = ref(false)

const toggleMobileMenu = () => {
  isMobileMenuOpen.value = !isMobileMenuOpen.value
}

const logout = () => {
  userStore.logout()
  cartStore.clearCart()
  router.push('/login')
  messageStore.showMessage('تم تسجيل الخروج بنجاح.', 'success')
}

const logoutAndCloseMenu = () => {
  logout()
  toggleMobileMenu()
}

onMounted(() => {
  userStore.loadUserFromLocalStorage()
  cartStore.loadCartFromLocalStorage()
})
</script>

<style scoped>
/* Scoped styles for App.vue if needed, though Tailwind handles most */
/* Fade in animation for modal */
@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}
.animate-fade-in {
  animation: fadeIn 0.3s ease-out forwards;
}
</style>

