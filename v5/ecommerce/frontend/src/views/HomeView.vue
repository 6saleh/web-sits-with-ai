<template>
  <div>
    <!-- Hero Section -->
    <section class="bg-gradient-to-r from-blue-600 to-purple-600 text-white py-20 px-4 rounded-b-3xl mb-12 shadow-xl flex flex-col md:flex-row items-center justify-center text-center md:text-right overflow-hidden">
      <div class="md:w-1/2 p-4 animate-fade-in-up">
        <h1 class="text-5xl md:text-6xl font-extrabold mb-4 leading-tight">مرحباً بك في متجرنا الرقمي!</h1>
        <p class="text-xl md:text-2xl mb-8 opacity-90">استكشف أحدث المنتجات وأفضل العروض حصرياً لك.</p>
        <div class="flex flex-col sm:flex-row justify-center md:justify-end space-y-4 sm:space-y-0 sm:space-x-4 sm:space-x-reverse">
          <router-link to="/products" class="bg-white text-blue-700 px-8 py-4 rounded-full text-lg font-bold hover:bg-gray-100 transition duration-300 transform hover:scale-105 shadow-lg">
            تسوق الآن
          </router-link>
          <a href="#offers" class="border-2 border-white text-white px-8 py-4 rounded-full text-lg font-bold hover:bg-white hover:text-blue-700 transition duration-300 transform hover:scale-105 shadow-lg">
            اكتشف العروض
          </a>
        </div>
      </div>
      <div class="md:w-1/2 p-4 mt-8 md:mt-0 flex justify-center animate-float">
        <img src="https://images.unsplash.com/photo-1607082348824-0a96f2a4b9da?ixlib=rb-4.0.3&q=80&fm=jpg&crop=entropy&cs=tinysrgb&w=800&h=600&fit=crop" alt="Digital Shopping" class="max-w-full h-auto rounded-3xl shadow-2xl border-4 border-white">
      </div>
    </section>

    <!-- Categories Section -->
    <section class="py-12 bg-white rounded-2xl shadow-lg mb-12">
      <div class="container mx-auto px-4">
        <h2 class="text-4xl font-extrabold text-center text-gray-800 mb-10 relative">
          الفئات المميزة
          <span class="absolute bottom-[-10px] right-1/2 transform translate-x-1/2 w-20 h-1 bg-blue-500 rounded-full"></span>
        </h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8">
          <div v-for="category in categories" :key="category.name"
               @click="navigateToCategory(category.slug)"
               class="bg-blue-50 text-center p-8 rounded-xl shadow-md cursor-pointer transform transition-all duration-300 hover:scale-105 hover:shadow-xl hover:bg-blue-100 group">
            <div class="w-20 h-20 bg-gradient-to-br from-blue-500 to-purple-500 text-white rounded-full flex items-center justify-center text-3xl mx-auto mb-6 shadow-lg group-hover:from-blue-600 group-hover:to-purple-600 transition-all duration-300">
              <i :class="category.icon"></i>
            </div>
            <h3 class="text-2xl font-semibold text-gray-800 group-hover:text-blue-700 transition duration-300">{{ category.name }}</h3>
          </div>
        </div>
      </div>
    </section>

    <!-- Featured Products Section -->
    <section class="py-12" id="products">
      <div class="container mx-auto px-4">
        <div class="flex justify-between items-center mb-10 flex-wrap gap-4">
          <h2 class="text-4xl font-extrabold text-gray-800 relative pb-3">
            المنتجات المميزة
            <span class="absolute bottom-0 right-0 w-16 h-1 bg-blue-500 rounded-full"></span>
          </h2>
          <select v-model="sortBy" @change="fetchProducts"
                  class="p-3 border border-gray-300 rounded-lg shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-700">
            <option value="">الترتيب حسب</option>
            <option value="newest">الأحدث</option>
            <option value="price-asc">السعر: من الأقل للأعلى</option>
            <option value="price-desc">السعر: من الأعلى للأقل</option>
          </select>
        </div>

        <div v-if="loading" class="flex justify-center items-center h-64">
          <div class="animate-spin rounded-full h-16 w-16 border-t-4 border-b-4 border-blue-500"></div>
          <p class="text-xl text-gray-600 mr-4">جاري تحميل المنتجات...</p>
        </div>
        <div v-else-if="products.length > 0" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-8">
          <ProductCard v-for="product in products" :key="product._id" :product="product"
                       @quick-view="showQuickViewModal" />
        </div>
        <div v-else class="text-center py-20 bg-white rounded-lg shadow-md">
          <i class="fas fa-box-open text-gray-400 text-6xl mb-4"></i>
          <h3 class="text-2xl text-gray-600 mb-2">لا توجد منتجات حالياً</h3>
          <p class="text-gray-500">نعمل على إضافة المزيد من المنتجات قريباً!</p>
        </div>

        <!-- Pagination (Basic example) -->
        <div v-if="products.length > 0 && products.length >= perPage" class="flex justify-center mt-12 space-x-4">
          <button @click="changePage(currentPage - 1)" :disabled="currentPage === 1"
                  class="px-5 py-3 bg-blue-600 text-white rounded-lg shadow-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition duration-300">
            السابق
          </button>
          <span class="px-5 py-3 text-lg font-semibold text-gray-700">الصفحة {{ currentPage }}</span>
          <button @click="changePage(currentPage + 1)"
                  class="px-5 py-3 bg-blue-600 text-white rounded-lg shadow-md hover:bg-blue-700 transition duration-300">
            التالي
          </button>
        </div>
      </div>
    </section>

    <!-- Quick View Modal -->
    <div v-if="showModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" @click.self="showModal = false">
      <div class="bg-white rounded-xl shadow-2xl p-8 max-w-2xl w-full relative transform transition-all duration-300 scale-95 opacity-0" :class="{'scale-100 opacity-100': showModal}">
        <button @click="showModal = false" class="absolute top-4 right-4 text-gray-500 hover:text-gray-800 text-2xl focus:outline-none">
          <i class="fas fa-times"></i>
        </button>
        <div v-if="selectedProduct" class="flex flex-col md:flex-row gap-8">
          <div class="md:w-1/2">
            <img :src="selectedProduct.image_url || 'https://placehold.co/400x400?text=Product'" :alt="selectedProduct.name" class="w-full h-auto rounded-lg shadow-md">
          </div>
          <div class="md:w-1/2">
            <h2 class="text-3xl font-bold text-gray-800 mb-3">{{ selectedProduct.name }}</h2>
            <div class="flex items-center text-yellow-400 text-lg mb-4">
              <i class="fas fa-star"></i><i class="fas fa-star"></i><i class="fas fa-star"></i><i class="fas fa-star"></i><i class="far fa-star"></i>
              <span class="text-gray-500 ml-2">(24 تقييم)</span>
            </div>
            <p class="text-blue-700 text-4xl font-extrabold mb-6">
              {{ selectedProduct.price.toFixed(2) }} ريال
              <span v-if="selectedProduct.old_price" class="text-lg text-gray-400 line-through mr-3">
                {{ selectedProduct.old_price.toFixed(2) }} ريال
              </span>
            </p>
            <p class="text-gray-600 mb-6">{{ selectedProduct.description }}</p>
            <button @click="handleAddToCart(selectedProduct)" class="w-full bg-blue-600 text-white py-3 rounded-lg text-lg font-semibold hover:bg-blue-700 transition duration-300 shadow-lg">
              <i class="fas fa-shopping-cart ml-2"></i> أضف إلى السلة
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Newsletter Section -->
    <section class="bg-gradient-to-r from-green-500 to-teal-500 text-white py-16 px-4 rounded-t-3xl mt-12 shadow-xl">
      <div class="container mx-auto flex flex-col md:flex-row items-center justify-between text-center md:text-right gap-8">
        <div class="md:w-1/2">
          <h3 class="text-4xl font-extrabold mb-3">اشترك في نشرتنا البريدية</h3>
          <p class="text-lg opacity-90">احصل على أحدث العروض والخصومات مباشرة في بريدك الإلكتروني.</p>
        </div>
        <form @submit.prevent="subscribeToNewsletter" class="md:w-1/2 flex flex-col sm:flex-row gap-4 w-full">
          <input type="email" v-model="newsletterEmail" placeholder="أدخل بريدك الإلكتروني" required
                 class="flex-grow p-4 rounded-full text-gray-800 focus:outline-none focus:ring-2 focus:ring-white text-lg shadow-inner">
          <button type="submit" :disabled="submittingNewsletter"
                  class="bg-white text-green-700 px-8 py-4 rounded-full text-lg font-bold hover:bg-gray-100 transition duration-300 transform hover:scale-105 shadow-lg flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed">
            <span v-if="submittingNewsletter" class="animate-spin rounded-full h-6 w-6 border-b-2 border-green-700 ml-2"></span>
            <span v-else>اشترك الآن</span>
          </button>
        </form>
        <p v-if="newsletterMessage" class="text-center mt-4 w-full text-lg font-medium">{{ newsletterMessage }}</p>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import ProductCard from '@/components/ProductCard.vue'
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

const router = useRouter()
const cartStore = useCartStore()
const messageStore = useMessageStore()

const products = ref<Product[]>([])
const loading = ref(true)
const currentPage = ref(1)
const perPage = 12
const sortBy = ref('')

const categories = [
  { name: 'إلكترونيات', icon: 'fas fa-mobile-alt', slug: 'electronics' },
  { name: 'ملابس', icon: 'fas fa-tshirt', slug: 'clothing' },
  { name: 'أثاث', icon: 'fas fa-chair', slug: 'furniture' },
  { name: 'كتب', icon: 'fas fa-book', slug: 'books' },
]

const newsletterEmail = ref('')
const newsletterMessage = ref('')
const submittingNewsletter = ref(false)

const showModal = ref(false)
const selectedProduct = ref<Product | null>(null)

const fetchProducts = async () => {
  loading.value = true
  try {
    let url = `/api/products?page=${currentPage.value}&per_page=${perPage}`
    if (sortBy.value) {
      if (sortBy.value === 'price-asc') {
        url += '&sort_by=price&sort_order=asc'
      } else if (sortBy.value === 'price-desc') {
        url += '&sort_by=price&sort_order=desc'
      } else if (sortBy.value === 'newest') {
        url += '&sort_by=newest'
      }
    }

    const response = await fetch(url)
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    const data = await response.json()
    products.value = data
  } catch (error) {
    console.error('Error fetching products:', error)
    messageStore.showMessage('فشل تحميل المنتجات. يرجى المحاولة لاحقاً.', 'error');
  } finally {
    loading.value = false
  }
}

const navigateToCategory = (categorySlug: string) => {
  router.push(`/products?category=${categorySlug}`)
}

const changePage = (page: number) => {
  if (page > 0) {
    currentPage.value = page
    fetchProducts()
  }
}

const handleAddToCart = (product: Product) => {
  cartStore.addItem({ product_id: product._id, quantity: 1, product: product });
  messageStore.showMessage(`تمت إضافة ${product.name} إلى السلة!`, 'success');
  showModal.value = false
}

const showQuickViewModal = (product: Product) => {
  selectedProduct.value = product
  showModal.value = true
}

const subscribeToNewsletter = async () => {
  submittingNewsletter.value = true
  newsletterMessage.value = ''
  try {
    const response = await fetch('/api/newsletter/subscribe', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email: newsletterEmail.value }),
    })
    const data = await response.json()
    newsletterMessage.value = data.message
    newsletterEmail.value = ''
  } catch (error) {
    console.error('Error subscribing to newsletter:', error)
    newsletterMessage.value = 'حدث خطأ أثناء الاشتراك. يرجى المحاولة مرة أخرى.'
  } finally {
    submittingNewsletter.value = false
    setTimeout(() => { newsletterMessage.value = '' }, 5000)
  }
}


onMounted(() => {
  fetchProducts()
})
</script>

<style scoped>
/* Animations */
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes float {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-15px);
  }
}

.animate-fade-in-up {
  animation: fadeInUp 1s ease-out forwards;
}

.animate-float {
  animation: float 3s ease-in-out infinite;
}

/* Modal transition */
.transform {
  transition: all 0.3s ease-out;
}
.scale-95 {
  transform: scale(0.95);
}
.scale-100 {
  transform: scale(1);
}
.opacity-0 {
  opacity: 0;
}
.opacity-100 {
  opacity: 1;
}
</style>
