<template>
  <div class="bg-white rounded-xl shadow-lg overflow-hidden transform transition-transform duration-300 hover:scale-105 hover:shadow-2xl flex flex-col">
    <div class="relative h-60 w-full overflow-hidden">
      <img :src="product.image_url || 'https://placehold.co/280x240/E0E0E0/333333?text=No+Image'" :alt="product.name" class="w-full h-full object-cover transition-transform duration-500 hover:scale-110">
      <span v-if="product.price < 50" class="absolute top-3 right-3 bg-red-600 text-white text-xs font-bold py-1 px-3 rounded-full shadow">
        عروض خاصة
      </span>
      <div class="absolute inset-0 bg-black bg-opacity-40 flex items-center justify-center space-x-3 opacity-0 hover:opacity-100 transition-opacity duration-300">
        <button @click="quickView" class="p-3 bg-white text-blue-600 rounded-full shadow-lg hover:bg-blue-600 hover:text-white transition duration-300" title="عرض سريع">
          <i class="fas fa-eye"></i>
        </button>
        <button class="p-3 bg-white text-red-500 rounded-full shadow-lg hover:bg-red-500 hover:text-white transition duration-300" title="أضف للمفضلة">
          <i class="far fa-heart"></i>
        </button>
      </div>
    </div>
    <div class="p-5 flex-grow flex flex-col justify-between">
      <div>
        <span class="text-gray-500 text-sm mb-1 block">{{ product.category }}</span>
        <router-link :to="`/products/${product._id}`" class="text-xl font-semibold text-gray-800 hover:text-blue-600 transition duration-300 block mb-2">
          {{ product.name }}
        </router-link>
        <div class="flex items-center text-yellow-400 text-sm mb-3">
          <i class="fas fa-star"></i><i class="fas fa-star"></i><i class="fas fa-star"></i><i class="fas fa-star"></i><i class="far fa-star"></i>
          <span class="text-gray-500 ml-2">(24)</span>
        </div>
      </div>
      <div class="flex items-baseline justify-between mt-auto pt-3">
        <span class="text-2xl font-bold text-blue-700">
          {{ product.price.toFixed(2) }} ريال
          <span v-if="product.old_price" class="text-sm text-gray-400 line-through mr-2">
            {{ product.old_price.toFixed(2) }} ريال
          </span>
        </span>
        <button @click="addToCart" class="px-5 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition duration-300 flex items-center justify-center text-sm font-medium shadow-md">
          <i class="fas fa-shopping-cart ml-2"></i> أضف للسلة
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { defineProps, defineEmits } from 'vue'
import { useRouter } from 'vue-router'
import { useCartStore } from '@/stores/cart'
import { useMessageStore } from '@/stores/message'

interface Product {
  _id: string;
  name: string;
  description: string;
  price: number;
  image_url?: string;
  category: string;
  old_price?: number;
}

const props = defineProps<{
  product: Product
}>()

const emit = defineEmits(['quickView'])
const router = useRouter()
const cartStore = useCartStore()
const messageStore = useMessageStore()

const addToCart = () => {
  cartStore.addItem({ product_id: props.product._id, quantity: 1, product: props.product });
  messageStore.showMessage(`تمت إضافة ${props.product.name} إلى السلة!`, 'success');
}

const quickView = () => {
  emit('quickView', props.product)
}
</script>

<style scoped>
/* No specific styles needed as Tailwind handles everything */
</style>
