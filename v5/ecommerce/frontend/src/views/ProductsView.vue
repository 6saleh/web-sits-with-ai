<template>
  <div class="container mx-auto p-4 py-8">
    <div class="flex justify-between items-center mb-8 flex-wrap gap-4">
      <h1 class="text-4xl font-extrabold text-gray-800 relative pb-3">
        جميع المنتجات
        <span class="absolute bottom-0 right-0 w-16 h-1 bg-blue-500 rounded-full"></span>
      </h1>
      <div class="flex flex-wrap items-center gap-4">
        <input type="text" v-model="searchQuery" @keyup.enter="fetchProducts" placeholder="بحث عن منتجات..."
               class="px-4 py-2 border border-gray-300 rounded-lg shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-700">
        <select v-model="selectedCategory" @change="fetchProducts"
                class="p-3 border border-gray-300 rounded-lg shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-700">
          <option value="">جميع الفئات</option>
          <option value="electronics">إلكترونيات</option>
          <option value="clothing">ملابس</option>
          <option value="furniture">أثاث</option>
          <option value="books">كتب</option>
          <!-- Add more categories as needed -->
        </select>
        <select v-model="sortBy" @change="fetchProducts"
                class="p-3 border border-gray-300 rounded-lg shadow-sm focus:ring-blue-500 focus:border-blue-500 text-gray-700">
          <option value="">الترتيب حسب</option>
          <option value="newest">الأحدث</option>
          <option value="price-asc">السعر: من الأقل للأعلى</option>
          <option value="price-desc">السعر: من الأعلى للأقل</option>
        </select>
      </div>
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
      <h3 class="text-2xl text-gray-600 mb-2">لا توجد منتجات مطابقة</h3>
      <p class="text-gray-500 mb-6">يرجى تعديل معايير البحث أو التصفية.</p>
      <button @click="resetFilters" class="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition duration-300">
        مسح الفلاتر
      </button>
    </div>

    <!-- Pagination -->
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
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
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

const route = useRoute()
const cartStore = useCartStore()
const messageStore = useMessageStore()

const products = ref<Product[]>([])
const loading = ref(true)
const currentPage = ref(1)
const perPage = 12
const searchQuery = ref(route.query.q ? String(route.query.q) : '')
const selectedCategory = ref(route.query.category ? String(route.query.category) : '')
const sortBy = ref('')

const showModal = ref(false)
const selectedProduct = ref<Product | null>(null)

const fetchProducts = async () => {
  loading.value = true
  messageStore.clearMessage()
  try {
    let url = `/api/products?page=${currentPage.value}&per_page=${perPage}`
    if (searchQuery.value) {
      url += `&q=${searchQuery.value}`
    }
    if (selectedCategory.value) {
      url += `&category=${selectedCategory.value}`
    }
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

const changePage = (page: number) => {
  if (page > 0) {
    currentPage.value = page
    fetchProducts()
  }
}

const resetFilters = () => {
  searchQuery.value = ''
  selectedCategory.value = ''
  sortBy.value = ''
  currentPage.value = 1
  fetchProducts()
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

watch(
  () => route.query,
  (newQuery) => {
    searchQuery.value = newQuery.q ? String(newQuery.q) : '';
    selectedCategory.value = newQuery.category ? String(newQuery.category) : '';
    currentPage.value = 1;
    fetchProducts();
  }
);


onMounted(() => {
  fetchProducts()
})
</script>

<style scoped>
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
