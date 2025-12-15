import { useState, useEffect } from 'react';

interface CartItem {
  id: number;
  quantity: number;
}

const useCart = () => {
  const [cartItems, setCartItems] = useState<CartItem[]>([]);

  useEffect(() => {
    const savedCart = localStorage.getItem('cart');
    if (savedCart) {
      setCartItems(JSON.parse(savedCart));
    }
  }, []);

  const saveCart = (items: CartItem[]) => {
    localStorage.setItem('cart', JSON.stringify(items));
    setCartItems(items);
  };

  const addToCart = (product: { id: number }) => {
    const existingItem = cartItems.find((item) => item.id === product.id);
    let newItems;
    
    if (existingItem) {
      newItems = cartItems.map((item) =>
        item.id === product.id ? { ...item, quantity: item.quantity + 1 } : item
      );
    } else {
      newItems = [...cartItems, { id: product.id, quantity: 1 }];
    }

    saveCart(newItems);
  };

  const removeFromCart = (productId: number) => {
    const newItems = cartItems.filter((item) => item.id !== productId);
    saveCart(newItems);
  };

  const clearCart = () => {
    saveCart([]);
  };

  return {
    cartItems,
    addToCart,
    removeFromCart,
    clearCart,
  };
};

export default useCart;
