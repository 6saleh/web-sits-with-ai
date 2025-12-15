/**
 * Core TypeScript types for the e-commerce application.
 */

export interface User {
  id: string;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  full_name: string;
}

export interface Product {
  id: string;
  name: string;
  slug: string;
  price: string;
  compare_price?: string;
  is_on_sale: boolean;
  is_in_stock: boolean;
  short_description: string;
  category_name: string;
  main_image?: ProductImage;
}

export interface ProductImage {
  id: string;
  image: string;
  alt_text: string;
  is_primary: boolean;
}

export interface Category {
  id: string;
  name: string;
  slug: string;
  description: string;
}

export interface CartItem {
  id: string;
  product: Product;
  quantity: number;
  total_price: string;
}

export interface Cart {
  id: string;
  items: CartItem[];
  total_items: number;
  subtotal: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  password: string;
  password_confirm: string;
}

export interface AuthResponse {
  user: User;
  token: string;
  message: string;
}