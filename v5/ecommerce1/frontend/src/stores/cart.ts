import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

interface ProductInCart {
  _id: string;
  name: string;
  description: string;
  price: number;
  image_url?: string;
  category: string;
}

interface CartItem {
  product_id: string;
  quantity: number;
  product: ProductInCart;
}

export const useCartStore = defineStore('cart', () => {
  const items = ref<CartItem[]>([])

  const itemCount = computed(() => items.value.reduce((count, item) => count + item.quantity, 0))
  const cartTotal = computed(() => items.value.reduce((total, item) => total + (item.product.price * item.quantity), 0))

  function addItem(payload: { product_id: string; quantity: number; product: ProductInCart }) {
    const existingItem = items.value.find(item => item.product_id === payload.product_id)
    if (existingItem) {
      existingItem.quantity += payload.quantity
    } else {
      items.value.push({
        product_id: payload.product_id,
        quantity: payload.quantity,
        product: payload.product
      })
    }
    saveCartToLocalStorage()
  }

  function removeItem(productId: string) {
    items.value = items.value.filter(item => item.product_id !== productId)
    saveCartToLocalStorage()
  }

  function updateItemQuantity(productId: string, newQuantity: number) {
    const item = items.value.find(i => i.product_id === productId)
    if (item) {
      item.quantity = Math.max(1, Math.min(10, newQuantity))
      saveCartToLocalStorage()
    }
  }

  function increaseQuantity(productId: string) {
    const item = items.value.find(i => i.product_id === productId)
    if (item && item.quantity < 10) {
      item.quantity++
      saveCartToLocalStorage()
    }
  }

  function decreaseQuantity(productId: string) {
    const item = items.value.find(i => i.product_id === productId)
    if (item) {
      if (item.quantity > 1) {
        item.quantity--
        saveCartToLocalStorage()
      } else {
        removeItem(productId)
      }
    }
  }

  function clearCart() {
    items.value = []
    localStorage.removeItem('cart')
  }

  function saveCartToLocalStorage() {
    const simplifiedCart = items.value.map(item => ({
      product_id: item.product_id,
      quantity: item.quantity,
      // To re-hydrate product details on load, you'd save minimal info
      //  or fetch from API. For this example, we'll include minimal details.
      product: {
          _id: item.product._id,
          name: item.product.name,
          price: item.product.price,
          image_url: item.product.image_url,
          category: item.product.category,
          description: item.product.description //  Include description if used in cart display
      }
    }))
    localStorage.setItem('cart', JSON.stringify(simplifiedCart))
  }

  function loadCartFromLocalStorage() {
    const storedCart = localStorage.getItem('cart')
    if (storedCart) {
      try {
        // When loading, ensure we parse correctly based on what was saved
        const parsedCart: CartItem[] = JSON.parse(storedCart)
        items.value = parsedCart
      } catch (e) {
        console.error("Failed to load cart from localStorage:", e)
        clearCart()
      }
    }
  }

  return {
    items,
    itemCount,
    cartTotal,
    addItem,
    removeItem,
    updateItemQuantity,
    increaseQuantity,
    decreaseQuantity,
    clearCart,
    saveCartToLocalStorage,
    loadCartFromLocalStorage
  }
})
