import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useMessageStore } from '@/stores/message'

import HomeView from '@/views/HomeView.vue'
import ProductsView from '@/views/ProductsView.vue'
import ProductDetailView from '@/views/ProductDetailView.vue'
import CheckoutView from '../views/CheckoutView.vue'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import CartView from '@/views/CartView.vue'
import AdminPanel from '@/views/AdminPanel.vue'
import NotFoundView from '@/views/NotFoundView.vue'
import ProfileView from '../views/ProfileView.vue'



const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView
    },
    {
      path: '/products',
      name: 'products',
      component: ProductsView
    },
    {
      path: '/products/:id',
      name: 'product-detail',
      component: ProductDetailView
    },
    {
      path: '/cart',
      name: 'cart',
      component: CartView,
      meta: { requiresAuth: true }
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView
    },
    {
      path: '/register',
      name: 'register',
      component: RegisterView
    },
    {
      path: '/admin',
      name: 'admin',
      component: AdminPanel,
      meta: { requiresAuth: true, requiresAdmin: true }
    },
    {
      path: '/:catchAll(.*)',
      name: 'NotFound',
      component: NotFoundView
    }
  ]
})

// Navigation Guard
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  const messageStore = useMessageStore()

  userStore.loadUserFromLocalStorage()

  if (to.meta.requiresAuth && !userStore.isAuthenticated) {
    messageStore.showMessage('يرجى تسجيل الدخول للوصول إلى هذه الصفحة.', 'error')
    next('/login')
  } else if (to.meta.requiresAdmin && !userStore.isAdmin) {
    messageStore.showMessage('غير مصرح لك بالوصول إلى هذه الصفحة.', 'error')
    next('/')
  } else if ((to.name === 'login' || to.name === 'register') && userStore.isAuthenticated) {
    messageStore.showMessage('أنت مسجل الدخول بالفعل.', 'info')
    next('/')
  }
  else {
    next()
  }
})

export default router
