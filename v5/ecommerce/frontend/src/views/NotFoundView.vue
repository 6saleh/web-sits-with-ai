<template>
  <div class="flex flex-col items-center justify-center min-h-[calc(100vh-16rem)] text-center p-4">
    <i class="fas fa-exclamation-triangle text-red-500 text-8xl mb-6 animate-bounce-slow"></i>
    <h1 class="text-6xl font-extrabold text-gray-800 mb-4">404</h1>
    <h2 class="text-3xl font-semibold text-gray-700 mb-4">الصفحة غير موجودة</h2>
    <p class="text-lg text-gray-600 mb-8">عذراً، لا يمكننا العثور على الصفحة التي تبحث عنها.</p>
    <router-link to="/" class="px-8 py-4 bg-blue-600 text-white rounded-lg text-xl font-bold hover:bg-blue-700 transition duration-300 shadow-lg">
      العودة للصفحة الرئيسية
    </router-link>
  </div>
</template>

<script setup lang="ts">
// No script needed for a simple 404 page
</script>

<style scoped>
@keyframes bounceSlow {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-20px);
  }
}
.animate-bounce-slow {
  animation: bounceSlow 2s infinite ease-in-out;
}
</style>
