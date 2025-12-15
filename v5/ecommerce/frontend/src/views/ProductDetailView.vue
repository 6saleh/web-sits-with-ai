<template>
  <div v-if="loading" class="flex justify-center items-center h-screen">
    <div class="animate-spin rounded-full h-20 w-20 border-t-4 border-b-4 border-blue-500"></div>
    <p class="text-xl text-gray-600 mr-4">جاري تحميل تفاصيل المنتج...</p>
  </div>
  <div v-else-if="product" class="container mx-auto p-4 py-8">
    <nav class="text-gray-500 text-sm mb-6">
      <router-link to="/" class="hover:text-blue-600">الرئيسية</router-link>
      <span class="mx-2">/</span>
      <router-link :to="`/products?category=${product.category}`" class="hover:text-blue-600">{{ product.category }}</router-link>
      <span class="mx-2">/</span>
      <span class="text-blue-600">{{ product.name }}</span>
    </nav>

    <div class="bg-white rounded-xl shadow-lg p-6 lg:p-10 flex flex-col lg:flex-row gap-8 lg:gap-12">
      <!-- Product Images -->
      <div class="lg:w-1/2 flex flex-col items-center">
        <img :src="mainImage" :alt="product.name" class="w-full max-h-96 object-contain rounded-lg shadow-md mb-4 border border-gray-200">
        <div class="flex space-x-2-reverse overflow-x-auto pb-2 justify-center">
          <img v-for="(img, index) in productImages" :key="index"
               :src="img" :alt="`Thumbnail ${index + 1}`"
               @click="setMainImage(img)"
               :class="{'border-blue-600 border-2 shadow-md': mainImage === img, 'border-gray-300': mainImage !== img}"
               class="w-20 h-20 object-cover rounded-md cursor-pointer transition-all duration-200 hover:scale-105 hover:border-blue-500">
        </div>
      </div>

      <!-- Product Info -->
      <div class="lg:w-1/2">
        <h1 class="text-4xl font-extrabold text-gray-900 mb-3 leading-tight">{{ product.name }}</h1>
        
        <div class="flex items-center text-yellow-500 text-lg mb-4">
          <i class="fas fa-star"></i><i class="fas fa-star"></i><i class="fas fa-star"></i><i class="fas fa-star"></i><i class="far fa-star"></i>
          <span class="text-gray-500 mr-2">(24 تقييم)</span>
          <span class="px-3 py-1 bg-blue-100 text-blue-800 text-sm font-semibold rounded-full mr-auto">{{ product.category }}</span>
        </div>

        <div class="flex items-baseline mb-6">
          <span class="text-5xl font-extrabold text-blue-700">{{ product.price.toFixed(2) }} ريال</span>
          <span v-if="product.old_price" class="text-xl text-gray-400 line-through mr-4">{{ product.old_price.toFixed(2) }} ريال</span>
          <span v-if="product.old_price" class="text-lg text-red-500 font-semibold mr-auto">وفر {{ (product.old_price - product.price).toFixed(2) }} ريال</span>
        </div>

        <p class="text-gray-700 leading-relaxed mb-6">{{ product.description }}</p>

        <div class="flex items-center space-x-4-reverse mb-6">
          <label for="quantity" class="text-gray-700 text-lg font-semibold">الكمية:</label>
          <div class="flex items-center border border-gray-300 rounded-md">
            <button @click="decreaseQuantity" class="px-4 py-2 text-gray-600 hover:bg-gray-100 transition-colors duration-200 rounded-r-md">
              <i class="fas fa-minus"></i>
            </button>
            <input type="number" v-model.number="quantity" min="1" max="10" class="w-16 text-center border-x border-gray-300 py-2 focus:outline-none focus:border-blue-500">
            <button @click="increaseQuantity" class="px-4 py-2 text-gray-600 hover:bg-gray-100 transition-colors duration-200 rounded-l-md">
              <i class="fas fa-plus"></i>
            </button>
          </div>
        </div>

        <div class="flex flex-col sm:flex-row gap-4 mb-8">
          <button @click="addToCart" :disabled="!userStore.isAuthenticated"
                  class="flex-1 bg-blue-600 text-white py-3 rounded-lg text-lg font-semibold hover:bg-blue-700 transition duration-300 shadow-md flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed">
            <i class="fas fa-shopping-cart ml-2"></i> أضف إلى السلة
          </button>
          <button class="flex-1 bg-gray-200 text-gray-800 py-3 rounded-lg text-lg font-semibold hover:bg-gray-300 transition duration-300 shadow-md flex items-center justify-center">
            <i class="far fa-heart ml-2"></i> أضف للمفضلة
          </button>
        </div>

        <ul class="text-gray-600 space-y-2 text-sm">
          <li class="flex items-center"><i class="fas fa-check-circle text-green-500 ml-2"></i> شحن مجاني للطلبات فوق 200 ريال</li>
          <li class="flex items-center"><i class="fas fa-check-circle text-green-500 ml-2"></i> إرجاع مجاني خلال 14 يوم</li>
          <li class="flex items-center"><i class="fas fa-check-circle text-green-500 ml-2"></i> ضمان الجودة الأصلية</li>
          <li class="flex items-center"><i class="fas fa-check-circle text-green-500 ml-2"></i> دعم فني على مدار الساعة</li>
        </ul>
      </div>
    </div>

    <!-- Product Tabs -->
    <div class="mt-12 bg-white rounded-xl shadow-lg p-6 lg:p-10">
      <div class="border-b border-gray-200 mb-6">
        <nav class="flex space-x-4-reverse">
          <button @click="activeTab = 'description'" :class="{'border-blue-600 text-blue-600': activeTab === 'description', 'border-transparent text-gray-600 hover:text-gray-800': activeTab !== 'description'}"
                  class="py-3 px-4 text-lg font-semibold border-b-2 transition-colors duration-200 focus:outline-none">الوصف</button>
          <button @click="activeTab = 'specs'" :class="{'border-blue-600 text-blue-600': activeTab === 'specs', 'border-transparent text-gray-600 hover:text-gray-800': activeTab !== 'specs'}"
                  class="py-3 px-4 text-lg font-semibold border-b-2 transition-colors duration-200 focus:outline-none">المواصفات</button>
          <button @click="activeTab = 'reviews'" :class="{'border-blue-600 text-blue-600': activeTab === 'reviews', 'border-transparent text-gray-600 hover:text-gray-800': activeTab !== 'reviews'}"
                  class="py-3 px-4 text-lg font-semibold border-b-2 transition-colors duration-200 focus:outline-none">التقييمات</button>
        </nav>
      </div>
      <div class="tab-content">
        <div v-if="activeTab === 'description'" class="prose max-w-none text-gray-700">
          <h3 class="text-2xl font-bold mb-3">وصف المنتج</h3>
          <p>{{ product.description }}</p>
          <p>هذا المنتج مصنوع من أجود المواد ويلبي جميع معايير الجودة العالمية. يتميز بتصميم عصري وألوان جذابة تناسب جميع الأذواق.</p>
        </div>
        <div v-if="activeTab === 'specs'" class="text-gray-700">
          <h3 class="text-2xl font-bold mb-3">المواصفات الفنية</h3>
          <table class="w-full text-right border-collapse">
            <tbody>
              <tr class="border-b border-gray-200">
                <td class="py-2 px-3 font-semibold w-1/3">النوع</td>
                <td class="py-2 px-3">{{ product.category }}</td>
              </tr>
              <tr class="border-b border-gray-200">
                <td class="py-2 px-3 font-semibold">الماركة</td>
                <td class="py-2 px-3">ماركة عالمية</td>
              </tr>
              <tr class="border-b border-gray-200">
                <td class="py-2 px-3 font-semibold">الضمان</td>
                <td class="py-2 px-3">سنتان</td>
              </tr>
              <tr>
                <td class="py-2 px-3 font-semibold">بلد المنشأ</td>
                <td class="py-2 px-3">الصين</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-if="activeTab === 'reviews'">
          <h3 class="text-2xl font-bold mb-3">تقييمات العملاء</h3>
          <!-- Reviews Summary -->
          <div class="flex flex-col md:flex-row items-center md:items-start gap-8 bg-gray-50 p-6 rounded-lg mb-6">
            <div class="text-center md:text-right">
              <div class="text-6xl font-bold text-blue-700">4.5</div>
              <div class="flex justify-center md:justify-end text-yellow-500 text-2xl mb-2">
                <i class="fas fa-star"></i><i class="fas fa-star"></i><i class="fas fa-star"></i><i class="fas fa-star"></i><i class="far fa-star"></i>
              </div>
              <div class="text-gray-600 text-lg">(24 تقييم)</div>
            </div>
            <div class="flex-1 w-full">
              <div v-for="(percentage, stars) in {5: 70, 4: 20, 3: 5, 2: 3, 1: 2}" :key="stars" class="flex items-center mb-2">
                <span class="text-gray-600 w-16 text-sm">{{ stars }} نجوم</span>
                <div class="flex-1 bg-gray-200 rounded-full h-3 mx-2">
                  <div class="bg-blue-500 h-full rounded-full" :style="{ width: percentage + '%' }"></div>
                </div>
                <span class="text-gray-600 text-sm">{{ percentage }}%</span>
              </div>
            </div>
          </div>
          <!-- Reviews List -->
          <div class="space-y-6">
            <div class="border-b border-gray-200 pb-6 last:border-b-0" v-for="review in sampleReviews" :key="review.author">
              <div class="flex justify-between items-center mb-2">
                <div class="font-semibold text-lg text-gray-800">{{ review.author }}</div>
                <div class="text-gray-500 text-sm">{{ review.date }}</div>
              </div>
              <div class="flex items-center text-yellow-500 text-base mb-2">
                <i v-for="n in review.rating" :key="n" class="fas fa-star"></i>
                <i v-for="n in (5 - review.rating)" :key="n" class="far fa-star"></i>
              </div>
              <p class="text-gray-700 leading-relaxed">{{ review.content }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Related Products Section -->
    <div class="mt-12">
      <h2 class="text-4xl font-extrabold text-gray-800 mb-8 relative pb-3">
        منتجات مشابهة
        <span class="absolute bottom-0 right-0 w-16 h-1 bg-blue-500 rounded-full"></span>
      </h2>
      <div v-if="relatedProducts.length > 0" class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-8">
        <ProductCard v-for="rp in relatedProducts" :key="rp._id" :product="rp"
                     @quick-view="showQuickViewModal" />
      </div>
      <div v-else class="text-center py-10 bg-white rounded-lg shadow-md text-gray-600">
        <p>لا توجد منتجات مشابهة حالياً.</p>
      </div>
    </div>
  </div>
  <div v-else class="text-center py-20 bg-white rounded-lg shadow-md">
    <i class="fas fa-exclamation-circle text-red-400 text-6xl mb-4"></i>
    <h3 class="text-2xl text-gray-600 mb-2">عذراً، المنتج غير موجود!</h3>
    <p class="text-gray-500 mb-6">قد يكون الرابط خاطئاً أو تم حذف المنتج.</p>
    <router-link to="/products" class="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition duration-300">
      العودة للمنتجات
    </router-link>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import ProductCard from '@/components/ProductCard.vue'
import { useCartStore } from '@/stores/cart'
import { useUserStore } from '@/stores/user'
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

const route = useRoute()
const cartStore = useCartStore()
const userStore = useUserStore()
const messageStore = useMessageStore()

const product = ref<Product | null>(null)
const relatedProducts = ref<Product[]>([])
const loading = ref(true)
const quantity = ref(1)
const activeTab = ref('description')

// Dummy product images for demonstration
const productImages = ref<string[]>([])

// Sample reviews data
const sampleReviews = [
  { author: 'أحمد محمد', date: '15 أكتوبر 2023', rating: 5, content: 'منتج رائع جداً وجودته ممتازة، أنصح به بشدة!' },
  { author: 'فاطمة علي', date: '10 أكتوبر 2023', rating: 4, content: 'جيد ولكن يمكن تحسين التغليف قليلاً.' },
  { author: 'خالد ناصر', date: '01 نوفمبر 2023', rating: 5, content: 'وصل المنتج بسرعة، والجودة تفوق التوقعات!' },
]

const fetchProductAndRelated = async () => {
  loading.value = true
  const productId = route.params.id as string
  if (!productId) {
    product.value = null
    loading.value = false
    return
  }

  try {
    const productResponse = await fetch(`/api/products/${productId}`)
    if (!productResponse.ok) {
      if (productResponse.status === 404) {
        product.value = null
      }
      throw new Error(`Failed to fetch product: ${productResponse.statusText}`)
    }
    const productData: Product = await productResponse.json()
    product.value = productData

    if (productData.image_url) {
      mainImage.value = productData.image_url
      productImages.value = [
        productData.image_url,
        'https://placehold.co/100x100/F0F0F0/555555?text=Image+2',
        'https://placehold.co/100x100/E0E0E0/444444?text=Image+3',
        'https://placehold.co/100x100/D0D0D0/333333?text=Image+4'
      ];
    } else {
      mainImage.value = 'https://placehold.co/600x600?text=No+Image';
      productImages.value = [
        'https://placehold.co/100x100/F0F0F0/555555?text=Image+1',
        'https://placehold.co/100x100/E0E0E0/444444?text=Image+2',
        'https://placehold.co/100x100/D0D0D0/333333?text=Image+3',
        'https://placehold.co/100x100/C0C0C0/222222?text=Image+4'
      ];
    }

    if (productData.category) {
      const relatedResponse = await fetch(`/api/products/related/${productId}/${productData.category}`)
      if (relatedResponse.ok) {
        relatedProducts.value = await relatedResponse.json()
      } else {
        console.warn('Could not fetch related products.')
        relatedProducts.value = []
      }
    }
  } catch (error) {
    console.error('Error fetching product details:', error)
    messageStore.showMessage('فشل تحميل تفاصيل المنتج. يرجى التأكد من الرابط أو المحاولة لاحقاً.', 'error');
    product.value = null
  } finally {
    loading.value = false
  }
}

const mainImage = ref('')

const setMainImage = (imageSrc: string) => {
  mainImage.value = imageSrc
}

const increaseQuantity = () => {
  if (quantity.value < 10) {
    quantity.value++
  }
}

const decreaseQuantity = () => {
  if (quantity.value > 1) {
    quantity.value--
  }
}

const addToCart = () => {
  if (product.value) {
    cartStore.addItem({ product_id: product.value._id, quantity: quantity.value, product: product.value });
    messageStore.showMessage(`تمت إضافة ${quantity.value} من ${product.value.name} إلى السلة!`, 'success');
  }
}

watch(() => route.params.id, (newId, oldId) => {
  if (newId && newId !== oldId) {
    fetchProductAndRelated()
  }
})

onMounted(() => {
  fetchProductAndRelated()
})
</script>

<style scoped>
/* No specific styles needed as Tailwind handles everything */
.space-x-2-reverse > :not([hidden]) ~ :not([hidden]) {
  margin-right: calc(0.5rem * var(--tw-space-x-reverse));
  margin-left: calc(0.5rem * (1 - var(--tw-space-x-reverse)));
}
.space-x-4-reverse > :not([hidden]) ~ :not([hidden]) {
  margin-right: calc(1rem * var(--tw-space-x-reverse));
  margin-left: calc(1rem * (1 - var(--tw-space-x-reverse)));
}
[dir="rtl"] .space-x-4-reverse > :not([hidden]) ~ :not([hidden]) {
  --tw-space-x-reverse: 1;
}
</style>
