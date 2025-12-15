/**
 * API client configuration for the e-commerce frontend.
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

/**
 * Simple API client for making HTTP requests
 */
export class ApiClient {
  private baseUrl: string;
  private token: string | null = null;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl;
    if (typeof window !== 'undefined') {
      this.token = localStorage.getItem('auth_token');
    }
  }

  setToken(token: string) {
    this.token = token;
    if (typeof window !== 'undefined') {
      localStorage.setItem('auth_token', token);
    }
  }

  clearToken() {
    this.token = null;
    if (typeof window !== 'undefined') {
      localStorage.removeItem('auth_token');
    }
  }

  private getHeaders(): Record<string, string> {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    };
    if (this.token) {
      headers.Authorization = `Token ${this.token}`;
    }
    return headers;
  }

  async get<T>(endpoint: string): Promise<T> {
    const response = await fetch(`${this.baseUrl}${endpoint}`, {
      headers: this.getHeaders(),
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return response.json();
  }

  async post<T>(endpoint: string, data?: any): Promise<T> {
    const response = await fetch(`${this.baseUrl}${endpoint}`, {
      method: 'POST',
      headers: this.getHeaders(),
      body: data ? JSON.stringify(data) : undefined,
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return response.json();
  }
}

export const apiClient = new ApiClient();

export const API_ENDPOINTS = {
  AUTH: {
    REGISTER: '/auth/users/register/',
    LOGIN: '/auth/users/login/',
    LOGOUT: '/auth/users/logout/',
    PROFILE: '/auth/users/profile/',
  },
  PRODUCTS: {
    LIST: '/products/products/',
    DETAIL: (slug: string) => `/products/products/${slug}/`,
    FEATURED: '/products/products/featured/',
  },
  CATEGORIES: {
    LIST: '/products/categories/',
  },
  CART: {
    GET: '/orders/cart/',
    ADD_ITEM: '/orders/cart/add_item/',
  },
} as const;