<template>
  <div class="container mx-auto p-4 py-8">
    <h1 class="text-4xl font-extrabold text-gray-800 mb-8 text-center">لوحة التحكم</h1>

    <div v-if="loading" class="flex justify-center items-center h-64">
      <div class="animate-spin rounded-full h-16 w-16 border-t-4 border-b-4 border-blue-500"></div>
      <p class="text-xl text-gray-600 mr-4">جاري تحميل البيانات...</p>
    </div>
    <div v-else class="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <!-- Add New Product -->
      <div class="bg-white rounded-xl shadow-lg p-6 lg:p-8">
        <h2 class="text-3xl font-bold text-gray-800 mb-6">إضافة منتج جديد</h2>
        <form @submit.prevent="addProduct" class="space-y-6">
          <div>
            <label for="product-name" class="block text-lg font-medium text-gray-700 mb-2">اسم المنتج:</label>
            <input type="text" id="product-name" v-model="newProduct.name" required
                   class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500 text-lg">
          </div>
          <div>
            <label for="product-description" class="block text-lg font-medium text-gray-700 mb-2">الوصف:</label>
            <textarea id="product-description" v-model="newProduct.description" rows="4" required
                      class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500 text-lg"></textarea>
          </div>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label for="product-price" class="block text-lg font-medium text-gray-700 mb-2">السعر (ريال):</label>
              <input type="number" id="product-price" v-model.number="newProduct.price" step="0.01" required
                     class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500 text-lg">
            </div>
            <div>
              <label for="product-category" class="block text-lg font-medium text-gray-700 mb-2">الفئة:</label>
              <input type="text" id="product-category" v-model="newProduct.category" required
                     class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500 text-lg">
            </div>
          </div>
          <div>
            <label for="product-image" class="block text-lg font-medium text-gray-700 mb-2">رابط الصورة (URL):</label>
            <input type="url" id="product-image" v-model="newProduct.image_url"
                   class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-blue-500 focus:border-blue-500 text-lg">
          </div>
          <button type="submit" :disabled="addingProduct"
                  class="w-full bg-blue-600 text-white py-3 rounded-lg text-xl font-bold hover:bg-blue-700 transition duration-300 flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed">
            <span v-if="addingProduct" class="animate-spin rounded-full h-7 w-7 border-b-2 border-white ml-2"></span>
            <span v-else>إضافة المنتج</span>
          </button>
        </form>
      </div>

      <!-- Orders List -->
      <div class="bg-white rounded-xl shadow-lg p-6 lg:p-8">
        <h2 class="text-3xl font-bold text-gray-800 mb-6">الطلبات</h2>
        <div v-if="orders.length > 0" class="overflow-x-auto">
          <table class="min-w-full bg-white text-right">
            <thead>
              <tr class="bg-gray-100 text-gray-700 uppercase text-sm leading-normal">
                <th class="py-3 px-6">رقم الطلب</th>
                <th class="py-3 px-6">المستخدم</th>
                <th class="py-3 px-6">المجموع</th>
                <th class="py-3 px-6">الحالة</th>
                <th class="py-3 px-6">الإجراءات</th>
              </tr>
            </thead>
            <tbody class="text-gray-600 text-sm font-light">
              <tr v-for="order in orders" :key="order._id" class="border-b border-gray-200 hover:bg-gray-50">
                <td class="py-3 px-6 whitespace-nowrap">{{ order._id.substring(0, 8) }}...</td>
                <td class="py-3 px-6">{{ order.user_id.substring(0, 8) }}...</td>
                <td class="py-3 px-6">{{ order.total.toFixed(2) }} ريال</td>
                <td class="py-3 px-6">
                  <select v-model="order.status" @change="updateOrderStatus(order._id, order.status)"
                          class="px-3 py-1 border border-gray-300 rounded-md bg-white text-gray-700 focus:ring-blue-500 focus:border-blue-500">
                    <option value="pending">قيد الانتظار</option>
                    <option value="processing">قيد المعالجة</option>
                    <option value="shipped">تم الشحن</option>
                    <option value="delivered">تم التوصيل</option>
                    <option value="cancelled">ملغاة</option>
                  </select>
                </td>
                <td class="py-3 px-6">
                  <button @click="viewOrderDetails(order)" class="bg-blue-500 text-white px-3 py-1 rounded-md hover:bg-blue-600 text-xs">
                    التفاصيل
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else class="text-center py-10 text-gray-600">
          <p>لا توجد طلبات لعرضها.</p>
        </div>
      </div>
    </div>

    <!-- Order Details Modal -->
    <div v-if="showOrderModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4 animate-fade-in">
      <div class="bg-white rounded-xl shadow-2xl p-8 max-w-lg w-full relative">
        <button @click="showOrderModal = false" class="absolute top-4 right-4 text-gray-500 hover:text-gray-800 text-2xl focus:outline-none">
          <i class="fas fa-times"></i>
        </button>
        <h2 class="text-3xl font-bold text-gray-800 mb-6 text-center">تفاصيل الطلب #{{ selectedOrder?._id.substring(0, 8) }}...</h2>
        <div v-if="selectedOrder" class="space-y-4 text-gray-700">
          <p><span class="font-semibold">المعرف:</span> {{ selectedOrder._id }}</p>
          <p><span class="font-semibold">المستخدم:</span> {{ selectedOrder.user_id }}</p>
          <p><span class="font-semibold">الحالة:</span> <span :class="getStatusBadgeClass(selectedOrder.status)" class="px-3 py-1 rounded-full text-sm font-semibold">{{ getStatusText(selectedOrder.status) }}</span></p>
          <p><span class="font-semibold">تاريخ الطلب:</span> {{ new Date(selectedOrder.created_at).toLocaleDateString('ar-EG', { year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit' }) }}</p>
          <p><span class="font-semibold">الإجمالي:</span> {{ selectedOrder.total.toFixed(2) }} ريال</p>
          
          <h3 class="text-xl font-bold text-gray-800 mt-6 mb-3">المنتجات في الطلب:</h3>
          <ul class="space-y-3">
            <li v-for="item in selectedOrder.items" :key="item.product_id" class="flex justify-between items-center bg-gray-50 p-3 rounded-lg">
              <div class="flex items-center">
                <img :src="item.image_url || 'https://placehold.co/50x50?text=Item'" alt="Product Image" class="w-12 h-12 rounded-md object-cover ml-3">
                <span>{{ item.name }} (x{{ item.quantity }})</span>
              </div>
              <span class="font-semibold">{{ (item.price_at_purchase * item.quantity).toFixed(2) }} ريال</span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useMessageStore } from '@/stores/message'


interface Product {
  _id: string;
  name: string;
  description: string;
  price: number;
  image_url?: string;
  category: string;
}

interface OrderItem {
  product_id: string;
  quantity: number;
  price_at_purchase: number;
  name: string;
  image_url?: string;
}

interface Order {
  _id: string;
  user_id: string;
  items: OrderItem[];
  status: 'pending' | 'processing' | 'shipped' | 'delivered' | 'cancelled';
  total: number;
  created_at: string;
}

const router = useRouter()
const userStore = useUserStore()
const messageStore = useMessageStore()

const loading = ref(true)
const newProduct = ref<Omit<Product, '_id'>>({
  name: '',
  description: '',
  price: 0,
  image_url: '',
  category: ''
})
const addingProduct = ref(false)
const orders = ref<Order[]>([])

const showOrderModal = ref(false)
const selectedOrder = ref<Order | null>(null)

const getAuthHeaders = () => {
  const token = userStore.token
  if (!token) {
    messageStore.showMessage('الوصول غير مصرح به. يرجى تسجيل الدخول.', 'error')
    router.push('/login')
    throw new Error('No authentication token found.')
  }
  return {
    'Content-Type': 'application/json',
    'x-access-token': token
  }
}

const checkAdminStatus = () => {
  if (!userStore.isAuthenticated) {
    messageStore.showMessage('الوصول غير مصرح به. يرجى تسجيل الدخول كمسؤول.', 'error')
    router.push('/login')
    return false
  }
  if (!userStore.isAdmin) {
    messageStore.showMessage('غير مصرح لك بالوصول إلى هذه الصفحة.', 'error')
    router.push('/')
    return false
  }
  return true
}

const fetchAdminData = async () => {
  if (!checkAdminStatus()) {
    loading.value = false
    return
  }

  loading.value = true
  try {
    const headers = getAuthHeaders()

    const ordersResponse = await fetch('/api/admin/orders', { headers })
    if (!ordersResponse.ok) {
        const errorData = await ordersResponse.json();
        throw new Error(errorData.message || 'Failed to fetch orders');
    }
    orders.value = await ordersResponse.json()
    
  } catch (error: any) {
    console.error('Error fetching admin data:', error)
    messageStore.showMessage('فشل تحميل بيانات لوحة التحكم: ' + error.message, 'error')
  } finally {
    loading.value = false
  }
}

const addProduct = async () => {
  addingProduct.value = true
  messageStore.clearMessage()
  try {
    const headers = getAuthHeaders()
    const response = await fetch('/api/admin/products', {
      method: 'POST',
      headers: headers,
      body: JSON.stringify(newProduct.value)
    })

    const data = await response.json()
    if (response.ok) {
      messageStore.showMessage(data.message || 'تم إضافة المنتج بنجاح!', 'success')
      newProduct.value = { name: '', description: '', price: 0, image_url: '', category: '' }
      fetchAdminData()
    } else {
      messageStore.showMessage(data.message || 'فشل إضافة المنتج.', 'error')
    }
  } catch (error: any) {
    console.error('Add product error:', error)
    messageStore.showMessage('حدث خطأ في الاتصال بالخادم عند إضافة المنتج: ' + error.message, 'error')
  } finally {
    addingProduct.value = false
  }
}

const updateOrderStatus = async (orderId: string, status: Order['status']) => {
  messageStore.clearMessage()
  try {
    const headers = getAuthHeaders()
    const response = await fetch(`/api/admin/orders/${orderId}/status`, {
      method: 'PUT',
      headers: headers,
      body: JSON.stringify({ status: status })
    })

    const data = await response.json()
    if (response.ok) {
      messageStore.showMessage(data.message || 'تم تحديث حالة الطلب بنجاح!', 'success')
    } else {
      messageStore.showMessage(data.message || 'فشل تحديث حالة الطلب.', 'error')
    }
  } catch (error: any) {
    console.error('Update order status error:', error)
    messageStore.showMessage('حدث خطأ في الاتصال بالخادم عند تحديث حالة الطلب: ' + error.message, 'error')
  }
}

const viewOrderDetails = (order: Order) => {
  selectedOrder.value = order
  showOrderModal.value = true
}

const getStatusText = (status: Order['status']) => {
  switch (status) {
    case 'pending': return 'قيد الانتظار';
    case 'processing': return 'قيد المعالجة';
    case 'shipped': return 'تم الشحن';
    case 'delivered': return 'تم التوصيل';
    case 'cancelled': return 'ملغاة';
    default: return status;
  }
}

const getStatusBadgeClass = (status: Order['status']) => {
  switch (status) {
    case 'pending': return 'bg-yellow-100 text-yellow-800';
    case 'processing': return 'bg-blue-100 text-blue-800';
    case 'shipped': return 'bg-purple-100 text-purple-800';
    case 'delivered': return 'bg-green-100 text-green-800';
    case 'cancelled': return 'bg-red-100 text-red-800';
    default: return 'bg-gray-100 text-gray-800';
  }
}

onMounted(() => {
  fetchAdminData()
})
</script>

<style scoped>
@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}
.animate-fade-in {
  animation: fadeIn 0.3s ease-out forwards;
}
</style>
