<template>
  <div class="container mx-auto p-4 py-8">
    <h1 class="text-4xl font-extrabold text-gray-800 mb-8 text-center">سلة التسوق</h1>
    
    <div v-if="loading" class="flex justify-center items-center h-64">
      <div class="animate-spin rounded-full h-16 w-16 border-t-4 border-b-4 border-blue-500"></div>
      <p class="text-xl text-gray-600 mr-4">جاري تحميل السلة...</p>
    </div>
    <div v-else-if="cartStore.itemCount > 0" class="bg-white rounded-xl shadow-lg p-6 lg:p-8">
      <div class="overflow-x-auto">
        <table class="w-full text-right border-collapse">
          <thead>
            <tr class="bg-gray-100 text-gray-700 uppercase text-sm leading-normal">
              <th class="py-3 px-6 text-right">المنتج</th>
              <th class="py-3 px-6 text-right">السعر</th>
              <th class="py-3 px-6 text-center">الكمية</th>
              <th class="py-3 px-6 text-right">المجموع</th>
              <th class="py-3 px-6 text-right">الإجراءات</th>
            </tr>
          </thead>
          <tbody class="text-gray-600 text-sm font-light">
            <tr v-for="(item, index) in cartStore.items" :key="item.product._id" class="border-b border-gray-200 hover:bg-gray-50">
              <td class="py-4 px-6 text-right whitespace-nowrap">
                <div class="flex items-center">
                  <img :src="item.product.image_url || 'https://placehold.co/80x80?text=Product'" alt="Product Image" class="w-16 h-16 rounded-md object-cover ml-4 shadow-sm">
                  <span class="font-medium text-base">{{ item.product.name }}</span>
                </div>
              </td>
              <td class="py-4 px-6 text-right text-base">{{ item.product.price.toFixed(2) }} ريال</td>
              <td class="py-4 px-6 text-center">
                <div class="flex items-center justify-center space-x-2-reverse">
                  <button @click="cartStore.decreaseQuantity(item.product._id)" class="p-2 text-gray-600 hover:bg-gray-100 rounded-full">
                    <i class="fas fa-minus"></i>
                  </button>
                  <input type="number" v-model.number="item.quantity" @change="cartStore.updateItemQuantity(item.product._id, item.quantity)"
                         min="1" max="10" class="w-16 text-center border border-gray-300 rounded-md py-1 focus:outline-none focus:border-blue-500">
                  <button @click="cartStore.increaseQuantity(item.product._id)" class="p-2 text-gray-600 hover:bg-gray-100 rounded-full">
                    <i class="fas fa-plus"></i>
                  </button>
                </div>
              </td>
              <td class="py-4 px-6 text-right text-base font-semibold">{{ (item.product.price * item.quantity).toFixed(2) }} ريال</td>
              <td class="py-4 px-6 text-right">
                <button @click="cartStore.removeItem(item.product._id)" class="bg-red-500 text-white p-2 rounded-full hover:bg-red-600 transition duration-300">
                  <i class="fas fa-trash"></i>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      
      <div class="mt-8 flex justify-between items-center bg-blue-50 p-6 rounded-lg shadow-inner">
        <span class="text-2xl font-bold text-gray-800">الإجمالي:</span>
        <span class="text-4xl font-extrabold text-blue-700">{{ cartStore.cartTotal.toFixed(2) }} ريال</span>
      </div>
      
      <div class="text-left mt-8">
        <button @click="checkout" :disabled="checkoutLoading"
                class="bg-green-600 text-white py-4 px-8 rounded-lg text-2xl font-bold hover:bg-green-700 transition duration-300 shadow-xl flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed">
          <span v-if="checkoutLoading" class="animate-spin rounded-full h-8 w-8 border-b-2 border-white ml-2"></span>
          <span v-else><i class="fas fa-credit-card ml-2"></i> إتمام الشراء</span>
        </button>
      </div>
    </div>
    <div v-else class="text-center py-20 bg-white rounded-lg shadow-md">
      <i class="fas fa-shopping-cart text-gray-400 text-6xl mb-4"></i>
      <h3 class="text-2xl text-gray-600 mb-2">سلة التسوق فارغة</h3>
      <p class="text-gray-500 mb-6">لم تقم بإضافة أي منتجات إلى سلة التسوق بعد.</p>
      <router-link to="/products" class="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition duration-300">
        تسوق الآن
      </router-link>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useCartStore } from '@/stores/cart'
import { useUserStore } from '@/stores/user'
import { useMessageStore } from '@/stores/message'


const router = useRouter()
const cartStore = useCartStore()
const userStore = useUserStore()
const messageStore = useMessageStore()

const loading = ref(true)
const checkoutLoading = ref(false)

const checkout = async () => {
  checkoutLoading.value = true
  messageStore.clearMessage()
  
  if (!userStore.isAuthenticated) {
    messageStore.showMessage('يرجى تسجيل الدخول لإتمام عملية الشراء.', 'error')
    checkoutLoading.value = false
    router.push('/login')
    return
  }

  if (cartStore.itemCount === 0) {
    messageStore.showMessage('سلة التسوق فارغة، لا يمكن إتمام الشراء.', 'error')
    checkoutLoading.value = false
    return
  }

  const itemsToCheckout = cartStore.items.map(item => ({
    product_id: item.product._id,
    quantity: item.quantity
  }))

  try {
    const response = await fetch('/api/checkout', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-access-token': userStore.token || ''
      },
      body: JSON.stringify({ cart_items: itemsToCheckout })
    })

    const data = await response.json()

    if (response.ok) {
      messageStore.showMessage(data.message || 'تم إتمام الشراء بنجاح!', 'success')
      cartStore.clearCart()
    } else {
      messageStore.showMessage(data.message || 'فشل إتمام الشراء. يرجى المحاولة مرة أخرى.', 'error')
    }
  } catch (error) {
    console.error('Checkout error:', error)
    messageStore.showMessage('حدث خطأ في الاتصال بالخادم. يرجى المحاولة لاحقاً.', 'error')
  } finally {
    checkoutLoading.value = false
  }
}

onMounted(() => {
  loading.value = false
})
</script>

<style scoped>
.space-x-2-reverse > :not([hidden]) ~ :not([hidden]) {
  margin-right: calc(0.5rem * var(--tw-space-x-reverse));
  margin-left: calc(0.5rem * (1 - var(--tw-space-x-reverse)));
}
[dir="rtl"] .space-x-2-reverse > :not([hidden]) ~ :not([hidden]) {
  --tw-space-x-reverse: 1;
}
</style>
