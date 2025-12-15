# ملف لإنشاء هيكل المشروع تلقائياً (يمكنك تشغيله مرة واحدة)
# File to automatically create the project structure (run once)

import os
import zipfile

def create_directory_structure():
    """Creates the necessary directory structure for the project."""
    directories = [
        'ecommerce',
        'ecommerce/backend',
        'ecommerce/backend/app',
        'ecommerce/frontend',
        'ecommerce/frontend/public',
        'ecommerce/frontend/src',
        'ecommerce/frontend/src/assets',
        'ecommerce/frontend/src/components',
        'ecommerce/frontend/src/router',
        'ecommerce/frontend/src/views',
    ]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"تم إنشاء المجلد: {directory}")

def create_files_content():
    """Returns a dictionary with file paths and their content."""
    files_content = {
        # Backend Files
        'ecommerce/backend/app/__init__.py': '''from flask import Flask
from .config import Config
from .routes import api_bp
from flask_cors import CORS
from pymongo import MongoClient
import os

# Database initialization (simplified for direct use)
class Database:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._instance.client = None
            cls._instance.db = None
        return cls._instance

    def init_db(self, app):
        if self.client is None:
            mongo_uri = app.config.get('MONGO_URI')
            try:
                self.client = MongoClient(mongo_uri)
                self.client.admin.command('ping') # Test connection
                self.db = self.client[app.config.get('MONGO_DB_NAME', 'ecommerce')]
                print("MongoDB connection successful!")
            except Exception as e:
                print(f"MongoDB connection failed: {e}")
                # In a real app, you might want to raise the exception or log more verbosely
                # For now, we'll allow app to run, but DB operations will fail
                self.client = None # Ensure client is None if connection fails

db = Database()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Enable CORS for frontend requests
    CORS(app)

    # Initialize database
    db.init_db(app)

    # Register API blueprint
    app.register_blueprint(api_bp, url_prefix='/api')

    return app
''',
        'ecommerce/backend/app/config.py': '''import os
from dotenv import load_dotenv

load_dotenv() # Load environment variables from .env file

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'A_SECURE_AND_COMPLEX_SECRET_KEY')
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/ecommerce')
    MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'ecommerce')
''',
        'ecommerce/backend/app/models.py': '''from pymongo import MongoClient
from bson.objectid import ObjectId
import os
from dotenv import load_dotenv

load_dotenv()

# Centralized Database instance
class Database:
    def __init__(self):
        self.client = None
        self.db = None

    def init_db(self, app):
        if self.client is None:
            mongo_uri = app.config.get('MONGO_URI')
            db_name = app.config.get('MONGO_DB_NAME', 'ecommerce')
            try:
                self.client = MongoClient(mongo_uri)
                # Test connection
                self.client.admin.command('ping')
                self.db = self.client[db_name]
                print("MongoDB connection successful!")
            except Exception as e:
                print(f"MongoDB connection failed: {e}")
                self.client = None # Ensure client is None if connection fails
                # You might want to raise an exception or handle this more robustly in production
        
    def get_collection(self, name):
        if self.db is None:
            raise Exception("Database not initialized. Call init_db(app) first.")
        return self.db[name]

# Global database instance
db = Database()

class Product:
    def __init__(self):
        self.collection = db.get_collection('products')
    
    def create(self, data):
        return self.collection.insert_one(data)
    
    def get_all(self, limit=None, skip=0, sort_by=None, order=1):
        # Implement sorting based on frontend request
        cursor = self.collection.find()
        if sort_by:
            cursor = cursor.sort(sort_by, order)
        if skip:
            cursor = cursor.skip(skip)
        if limit:
            cursor = cursor.limit(limit)
        return list(cursor)
    
    def get_by_id(self, product_id):
        return self.collection.find_one({'_id': ObjectId(product_id)})
    
    def update(self, product_id, data):
        return self.collection.update_one(
            {'_id': ObjectId(product_id)},
            {'$set': data}
        )
    
    def delete(self, product_id):
        return self.collection.delete_one({'_id': ObjectId(product_id)})
    
    def search(self, query):
        return list(self.collection.find({
            '$or': [
                {'name': {'$regex': query, '$options': 'i'}},
                {'description': {'$regex': query, '$options': 'i'}},
                {'category': {'$regex': query, '$options': 'i'}}
            ]
        }))
    
    def get_by_category(self, category, limit=None, skip=0, sort_by=None, order=1):
        cursor = self.collection.find({'category': category})
        if sort_by:
            cursor = cursor.sort(sort_by, order)
        if skip:
            cursor = cursor.skip(skip)
        if limit:
            cursor = cursor.limit(limit)
        return list(cursor)
    
    def get_related_products(self, product_id, category, limit=4):
        return list(self.collection.find({
            '_id': {'$ne': ObjectId(product_id)},
            'category': category
        }).limit(limit))

class User:
    def __init__(self):
        self.collection = db.get_collection('users')
    
    def create(self, data):
        return self.collection.insert_one(data)
    
    def get_by_email(self, email):
        return self.collection.find_one({'email': email})
    
    def get_by_id(self, user_id):
        return self.collection.find_one({'_id': ObjectId(user_id)})
    
    def make_admin(self, user_id):
        return self.collection.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'is_admin': True}}
        )

class Order:
    def __init__(self):
        self.collection = db.get_collection('orders')
    
    def create(self, data):
        return self.collection.insert_one(data)
    
    def get_by_user(self, user_id):
        return list(self.collection.find({'user_id': ObjectId(user_id)}))
    
    def get_all(self):
        return list(self.collection.find())
    
    def update_status(self, order_id, status):
        return self.collection.update_one(
            {'_id': ObjectId(order_id)},
            {'$set': {'status': status}}
        )
''',
        'ecommerce/backend/app/routes.py': '''from flask import Blueprint, jsonify, request
from .models import Product, User, Order
from bson.objectid import ObjectId
from werkzeug.security import generate_password_hash, check_password_hash
# For JWT (JSON Web Tokens)
import jwt
import datetime
from functools import wraps
from flask import current_app as app # Access Flask app context for secret key

api_bp = Blueprint('api', __name__)

# Initialize models within the blueprint to ensure DB is initialized
product_model = Product()
user_model = User()
order_model = Order()

# JWT Token decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        # jwt is passed in headers
        if 'x-access-token' in request.headers:
            token = request.headers['x-access-token']
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        try:
            # decoding the token
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            current_user_data = user_model.get_by_id(data['user_id'])
            if not current_user_data:
                return jsonify({'message': 'Token is invalid!'}), 401
            # Add user object to request context (optional, but good practice)
            request.current_user = current_user_data
        except Exception as e:
            return jsonify({'message': f'Token is invalid or expired! {e}'}), 401
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    @token_required
    def decorated(*args, **kwargs):
        if not request.current_user.get('is_admin'):
            return jsonify({'message': 'Admin access required!'}), 403
        return f(*args, **kwargs)
    return decorated


# Helper to convert ObjectId to string for JSON serialization
def serialize_doc(doc):
    if doc:
        doc['_id'] = str(doc['_id'])
        # If there are nested ObjectIds, handle them too (e.g., in order items)
        if 'items' in doc and isinstance(doc['items'], list):
            for item in doc['items']:
                if 'product_id' in item and isinstance(item['product_id'], ObjectId):
                    item['product_id'] = str(item['product_id'])
                # If product data is embedded, serialize its _id
                if 'product' in item and '_id' in item['product'] and isinstance(item['product']['_id'], ObjectId):
                    item['product']['_id'] = str(item['product']['_id'])
        if 'user_id' in doc and isinstance(doc['user_id'], ObjectId):
            doc['user_id'] = str(doc['user_id'])
    return doc

# --- Product Endpoints ---
@api_bp.route('/products', methods=['GET'])
def get_products():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    category = request.args.get('category', None)
    search_query = request.args.get('q', None)
    sort_by = request.args.get('sort_by', None) # e.g., 'price'
    sort_order = request.args.get('sort_order', 'asc') # 'asc' or 'desc'

    skip = (page - 1) * per_page
    order_val = 1 if sort_order == 'asc' else -1

    if search_query:
        products = product_model.search(search_query)
    elif category:
        products = product_model.get_by_category(category, limit=per_page, skip=skip, sort_by=sort_by, order=order_val)
    else:
        products = product_model.get_all(limit=per_page, skip=skip, sort_by=sort_by, order=order_val)
    
    # Manually sort if sort_by is not a direct database field or requires custom logic
    if products and sort_by == 'newest': # Assuming _id generation time implies newest
        products.sort(key=lambda x: x['_id'].generation_time, reverse=True)
    elif products and sort_by == 'bestseller':
        # This would require actual sales data, mocking for now or skipping
        pass

    serialized_products = [serialize_doc(p) for p in products]
    return jsonify(serialized_products)

@api_bp.route('/products/<product_id>', methods=['GET'])
def get_product(product_id):
    product = product_model.get_by_id(product_id)
    if not product:
        return jsonify({'message': 'Product not found'}), 404
    serialized_product = serialize_doc(product)
    return jsonify(serialized_product)

@api_bp.route('/products/related/<product_id>/<category>', methods=['GET'])
def get_related_products(product_id, category):
    related_products = product_model.get_related_products(product_id, category)
    serialized_products = [serialize_doc(p) for p in related_products]
    return jsonify(serialized_products)

# --- User & Auth Endpoints ---
@api_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    if not all([name, email, password]):
        return jsonify({'message': 'Missing data'}), 400

    if user_model.get_by_email(email):
        return jsonify({'message': 'User with this email already exists'}), 409

    hashed_password = generate_password_hash(password)
    user_data = {
        'name': name,
        'email': email,
        'password': hashed_password,
        'is_admin': False
    }
    user_model.create(user_data)
    return jsonify({'message': 'User registered successfully'}), 201

@api_bp.route('/login', methods=['POST'])
def login():
    auth = request.get_json()
    email = auth.get('email')
    password = auth.get('password')

    if not email or not password:
        return jsonify({'message': 'Could not verify'}), 401

    user_data = user_model.get_by_email(email)
    if not user_data or not check_password_hash(user_data['password'], password):
        return jsonify({'message': 'Invalid credentials'}), 401

    # Generate JWT Token
    token = jwt.encode({
        'user_id': str(user_data['_id']),
        'is_admin': user_data.get('is_admin', False),
        'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=60) # Token expires in 60 minutes
    }, app.config['SECRET_KEY'], algorithm="HS256")

    return jsonify({
        'message': 'Login successful',
        'token': token,
        'user': {
            'id': str(user_data['_id']),
            'name': user_data['name'],
            'email': user_data['email'],
            'is_admin': user_data.get('is_admin', False)
        }
    }), 200

@api_bp.route('/user/me', methods=['GET'])
@token_required
def get_current_user():
    user_data = request.current_user
    # Ensure password hash is not sent
    user_data.pop('password', None)
    return jsonify(serialize_doc(user_data)), 200

# --- Cart & Order Endpoints ---
# Cart logic is typically handled client-side (frontend) and then sent to backend for checkout
@api_bp.route('/checkout', methods=['POST'])
@token_required
def checkout():
    data = request.get_json()
    cart_items = data.get('cart_items') # Expecting list of {product_id, quantity}
    user_id = request.current_user['_id'] # Get user_id from token

    if not cart_items:
        return jsonify({'message': 'Cart is empty'}), 400
    
    order_total = 0
    processed_items = []
    for item in cart_items:
        product_id = item.get('product_id')
        quantity = item.get('quantity')
        if not product_id or not quantity or quantity <= 0:
            continue # Skip invalid items

        product = product_model.get_by_id(product_id)
        if product:
            item_total = product['price'] * quantity
            order_total += item_total
            processed_items.append({
                'product_id': ObjectId(product_id), # Store as ObjectId
                'quantity': quantity,
                'price_at_purchase': product['price'], # Store price at time of purchase
                'name': product['name'] # Store product name for order history
            })
    
    if not processed_items:
        return jsonify({'message': 'No valid items in cart to checkout'}), 400

    order_data = {
        'user_id': ObjectId(user_id),
        'items': processed_items,
        'status': 'pending',
        'total': order_total,
        'created_at': datetime.datetime.utcnow()
    }
    order_model.create(order_data)
    return jsonify({'message': 'Order placed successfully'}), 201

@api_bp.route('/orders', methods=['GET'])
@token_required
def get_user_orders():
    user_id = request.current_user['_id']
    orders = order_model.get_by_user(user_id)
    serialized_orders = [serialize_doc(o) for o in orders]
    return jsonify(serialized_orders)

# --- Admin Endpoints ---
@api_bp.route('/admin/products', methods=['POST'])
@admin_required
def add_product():
    data = request.get_json()
    name = data.get('name')
    description = data.get('description')
    price = data.get('price')
    image_url = data.get('image_url')
    category = data.get('category')

    if not all([name, description, price, category]):
        return jsonify({'message': 'Missing product data'}), 400
    
    try:
        price = float(price)
    except ValueError:
        return jsonify({'message': 'Invalid price format'}), 400

    product_data = {
        'name': name,
        'description': description,
        'price': price,
        'image_url': image_url,
        'category': category
    }
    product_model.create(product_data)
    return jsonify({'message': 'Product added successfully'}), 201

@api_bp.route('/admin/orders', methods=['GET'])
@admin_required
def get_all_orders():
    orders = order_model.get_all()
    serialized_orders = [serialize_doc(o) for o in orders]
    return jsonify(serialized_orders)

@api_bp.route('/admin/orders/<order_id>/status', methods=['PUT'])
@admin_required
def update_order_status(order_id):
    data = request.get_json()
    status = data.get('status')
    if not status:
        return jsonify({'message': 'Status is required'}), 400
    
    order_model.update_status(order_id, status)
    return jsonify({'message': 'Order status updated successfully'}), 200

# Simple newsletter endpoint (no validation/DB for simplicity)
@api_bp.route('/newsletter/subscribe', methods=['POST'])
def newsletter_subscribe():
    data = request.get_json()
    email = data.get('email')
    if not email:
        return jsonify({'message': 'Email is required'}), 400
    # In a real app, you would save this email to a database
    print(f"Newsletter subscription request for: {email}")
    return jsonify({'message': 'Thanks for subscribing!'}), 200
''',
        'ecommerce/backend/requirements.txt': '''Flask==2.3.3
pymongo==4.5.0
python-dotenv==1.0.0
Flask-Cors==4.0.0
PyJWT==2.8.0
Werkzeug==2.3.7 # For generate_password_hash, check_password_hash
gunicorn==21.2.0 # For production deployment with Docker
''',
        'ecommerce/backend/.env': '''SECRET_KEY=your_very_secure_and_unique_secret_key_for_jwt_and_flask_sessions
MONGO_URI=mongodb://mongo:27017/ecommerce_db
MONGO_DB_NAME=ecommerce_db
''',
        'ecommerce/backend/wsgi.py': '''from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
''',
        'ecommerce/backend/Dockerfile': '''# Use official Python image as base
FROM python:3.9-slim-buster

# Set the working directory in the container
WORKDIR /app/backend

# Copy dependency files and install Python packages
COPY ./backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application files
COPY ./backend .

# Expose the port Flask app will run on
EXPOSE 5000

# Command to run the application using Gunicorn (production server)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "wsgi:app"]
''',

        # Frontend Files
        'ecommerce/frontend/package.json': '''{
  "name": "ecommerce-frontend",
  "version": "0.0.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vue-tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "vue": "^3.3.11",
    "vue-router": "^4.2.5"
  },
  "devDependencies": {
    "@tsconfig/node18": "^18.2.3",
    "@types/node": "^18.19.3",
    "@vitejs/plugin-vue": "^4.5.2",
    "@vue/tsconfig": "^0.5.0",
    "autoprefixer": "^10.4.17",
    "postcss": "^8.4.33",
    "tailwindcss": "^3.4.1",
    "typescript": "~5.3.0",
    "vite": "^5.0.10",
    "vue-tsc": "^1.8.27"
  }
}
''',
        'ecommerce/frontend/tsconfig.json': '''{
  "extends": "@vue/tsconfig/tsconfig.json",
  "compilerOptions": {
    "composite": true,
    "baseUrl": ".",
    "paths": {
      "@/*": [
        "./src/*"
      ]
    },
    "types": ["node"]
  },
  "include": ["src/**/*.ts", "src/**/*.d.ts", "src/**/*.tsx", "src/**/*.vue"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
''',
        'ecommerce/frontend/vite.config.ts': '''import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [
    vue(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    // Proxy API requests to the Flask backend during development
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\\/api/, '/api'),
      },
    },
  },
})
''',
        'ecommerce/frontend/src/main.ts': '''import './assets/index.css' // Tailwind CSS import

import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

const app = createApp(App)

app.use(router)

app.mount('#app')
''',
        'ecommerce/frontend/src/App.vue': '''<template>
  <div class="min-h-screen bg-gray-100 font-sans text-gray-800 antialiased" dir="rtl">
    <header class="bg-gradient-to-r from-blue-700 to-blue-500 text-white shadow-lg sticky top-0 z-50">
      <nav class="container mx-auto p-4 flex justify-between items-center flex-wrap">
        <router-link to="/" class="text-3xl font-bold flex items-center">
          <img src="/logo.png" alt="متجرنا" class="h-10 ml-2 rounded-full shadow-md">
          متجرنا
        </router-link>
        <div class="hidden md:flex space-x-6 text-lg">
          <router-link to="/" class="hover:text-blue-200 transition duration-300">الرئيسية</router-link>
          <router-link to="/products" class="hover:text-blue-200 transition duration-300">المنتجات</router-link>
          <router-link to="/cart" class="relative hover:text-blue-200 transition duration-300">
            <i class="fas fa-shopping-cart ml-1"></i> السلة
            <span v-if="cartItems.length > 0" class="absolute -top-2 -right-2 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">
              {{ cartItems.length }}
            </span>
          </router-link>
          <router-link to="/login" v-if="!isAuthenticated" class="hover:text-blue-200 transition duration-300">تسجيل الدخول</router-link>
          <router-link to="/register" v-if="!isAuthenticated" class="hover:text-blue-200 transition duration-300">إنشاء حساب</router-link>
          <button @click="logout" v-if="isAuthenticated" class="hover:text-blue-200 transition duration-300">تسجيل الخروج</button>
          <router-link to="/admin" v-if="isAdmin" class="hover:text-blue-200 transition duration-300">لوحة التحكم</router-link>
        </div>

        <!-- Mobile Menu Button -->
        <button @click="toggleMobileMenu" class="md:hidden text-white text-2xl focus:outline-none">
          <i :class="{'fa-bars': !isMobileMenuOpen, 'fa-times': isMobileMenuOpen}" class="fas"></i>
        </button>
      </nav>

      <!-- Mobile Menu -->
      <div v-if="isMobileMenuOpen" class="md:hidden bg-blue-800 pb-4">
        <router-link to="/" class="block py-2 px-4 text-white hover:bg-blue-700" @click="toggleMobileMenu">الرئيسية</router-link>
        <router-link to="/products" class="block py-2 px-4 text-white hover:bg-blue-700" @click="toggleMobileMenu">المنتجات</router-link>
        <router-link to="/cart" class="block py-2 px-4 text-white hover:bg-blue-700" @click="toggleMobileMenu">السلة</router-link>
        <router-link to="/login" v-if="!isAuthenticated" class="block py-2 px-4 text-white hover:bg-blue-700" @click="toggleMobileMenu">تسجيل الدخول</router-link>
        <router-link to="/register" v-if="!isAuthenticated" class="block py-2 px-4 text-white hover:bg-blue-700" @click="toggleMobileMenu">إنشاء حساب</router-link>
        <button @click="logoutAndCloseMenu" v-if="isAuthenticated" class="block w-full text-right py-2 px-4 text-white hover:bg-blue-700">تسجيل الخروج</button>
        <router-link to="/admin" v-if="isAdmin" class="block py-2 px-4 text-white hover:bg-blue-700" @click="toggleMobileMenu">لوحة التحكم</router-link>
      </div>
    </header>

    <main class="container mx-auto p-4 flex-grow">
      <router-view />
    </main>

    <footer class="bg-gray-900 text-white py-8 text-center mt-auto">
      <div class="container mx-auto px-4">
        <div class="flex justify-center space-x-8 mb-4">
          <a href="#" class="hover:text-blue-400 transition duration-300">من نحن</a>
          <a href="#" class="hover:text-blue-400 transition duration-300">اتصل بنا</a>
          <a href="#" class="hover:text-blue-400 transition duration-300">الشروط والأحكام</a>
          <a href="#" class="hover:text-blue-400 transition duration-300">سياسة الخصوصية</a>
        </div>
        <p class="text-gray-400">&copy; 2023 متجر إلكتروني. جميع الحقوق محفوظة.</p>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const isMobileMenuOpen = ref(false)

// Mock authentication state (replace with actual auth logic, e.g., Vuex/Pinia store)
const isAuthenticated = computed(() => {
  return localStorage.getItem('user_token') !== null
})

const isAdmin = computed(() => {
  const user = localStorage.getItem('user_data')
  return user ? JSON.parse(user).is_admin : false
})

// Mock cart items (replace with actual cart logic, e.g., Vuex/Pinia store)
const cartItems = ref([])
// In a real app, you would load cart items from local storage or an API

const toggleMobileMenu = () => {
  isMobileMenuOpen.value = !isMobileMenuOpen.value
}

const logout = () => {
  localStorage.removeItem('user_token')
  localStorage.removeItem('user_data')
  cartItems.value = [] // Clear cart on logout
  router.push('/login')
}

const logoutAndCloseMenu = () => {
  logout()
  toggleMobileMenu()
}
</script>

<style scoped>
/* Scoped styles for App.vue if needed, though Tailwind handles most */
</style>

''',
        'ecommerce/frontend/src/components/ProductCard.vue': '''<template>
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

const emit = defineEmits(['addToCart', 'quickView'])
const router = useRouter()

const addToCart = () => {
  // Emit event to parent to handle cart logic
  emit('addToCart', props.product)
}

const quickView = () => {
  // Emit event to parent to show quick view modal
  emit('quickView', props.product)
}
</script>

<style scoped>
/* No specific styles needed as Tailwind handles everything */
</style>
''',
        'ecommerce/frontend/src/views/HomeView.vue': '''<template>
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
                       @add-to-cart="handleAddToCart" @quick-view="showQuickViewModal" />
        </div>
        <div v-else class="text-center py-20 bg-white rounded-lg shadow-md">
          <i class="fas fa-box-open text-gray-400 text-6xl mb-4"></i>
          <h3 class="text-2xl text-gray-600 mb-2">لا توجد منتجات حالياً</h3>
          <p class="text-gray-500">نعمل على إضافة المزيد من المنتجات قريباً!</p>
        </div>

        <!-- Pagination (Basic example) -->
        <div v-if="products.length > 0 && products.length >= 12" class="flex justify-center mt-12 space-x-4">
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
import ProductCard from '@/components/ProductCard.vue' // Adjust path if necessary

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
const products = ref<Product[]>([])
const loading = ref(true)
const currentPage = ref(1)
const perPage = 12
const sortBy = ref('') // 'newest', 'price-asc', 'price-desc'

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
        url += '&sort_by=newest' // Backend should handle this to sort by creation date/id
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
    // Handle error, e.g., show a user-friendly message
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
  // This is a mock for client-side cart management.
  // In a real app, you'd add to a global state (Vuex/Pinia) and potentially sync with backend.
  alert(`تمت إضافة ${product.name} إلى السلة! (Mock Action)`)
  showModal.value = false // Close modal after adding to cart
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
    newsletterEmail.value = '' // Clear input
  } catch (error) {
    console.error('Error subscribing to newsletter:', error)
    newsletterMessage.value = 'حدث خطأ أثناء الاشتراك. يرجى المحاولة مرة أخرى.'
  } finally {
    submittingNewsletter.value = false
    setTimeout(() => { newsletterMessage.value = '' }, 5000) // Clear message after 5 seconds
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
''',
        'ecommerce/frontend/src/views/ProductDetailView.vue': '''<template>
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
          <button @click="addToCart" :disabled="!isAuthenticated"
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
                     @add-to-cart="handleAddToCart" @quick-view="showQuickViewModal" />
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
import { ref, onMounted, watch, computed } from 'vue'
import { useRoute } from 'vue-router'
import ProductCard from '@/components/ProductCard.vue' // Adjust path if necessary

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
const product = ref<Product | null>(null)
const relatedProducts = ref<Product[]>([])
const loading = ref(true)
const quantity = ref(1)
const activeTab = ref('description') // 'description', 'specs', 'reviews'

// Dummy product images for demonstration
const productImages = ref<string[]>([])

// Sample reviews data
const sampleReviews = [
  { author: 'أحمد محمد', date: '15 أكتوبر 2023', rating: 5, content: 'منتج رائع جداً وجودته ممتازة، أنصح به بشدة!' },
  { author: 'فاطمة علي', date: '10 أكتوبر 2023', rating: 4, content: 'جيد ولكن يمكن تحسين التغليف قليلاً.' },
  { author: 'خالد ناصر', date: '01 نوفمبر 2023', rating: 5, content: 'وصل المنتج بسرعة، والجودة تفوق التوقعات!' },
]

const isAuthenticated = computed(() => {
  return localStorage.getItem('user_token') !== null
})

const fetchProductAndRelated = async () => {
  loading.value = true
  const productId = route.params.id as string
  if (!productId) {
    product.value = null
    loading.value = false
    return
  }

  try {
    // Fetch main product
    const productResponse = await fetch(`/api/products/${productId}`)
    if (!productResponse.ok) {
      if (productResponse.status === 404) {
        product.value = null // Product not found
      }
      throw new Error(`Failed to fetch product: ${productResponse.statusText}`)
    }
    const productData: Product = await productResponse.json()
    product.value = productData

    // Set initial product images (mock if only one is provided)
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

    // Fetch related products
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
    product.value = null // Indicate product fetch failed
  } finally {
    loading.value = false
  }
}

const mainImage = ref('') // The currently displayed main image

const setMainImage = (imageSrc: string) => {
  mainImage.value = imageSrc
}

const increaseQuantity = () => {
  if (quantity.value < 10) { // Max quantity
    quantity.value++
  }
}

const decreaseQuantity = () => {
  if (quantity.value > 1) { // Min quantity
    quantity.value--
  }
}

const addToCart = () => {
  if (product.value) {
    // Implement actual cart logic here (e.g., add to Vuex/Pinia store)
    // For demonstration, just an alert
    alert(`تمت إضافة ${quantity.value} من ${product.value.name} إلى السلة!`)
  }
}

// Watch for route changes (e.g., navigating from one product to another)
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
''',
        'ecommerce/frontend/src/views/LoginView.vue': '''<template>
  <div class="flex items-center justify-center min-h-[calc(100vh-16rem)] p-4">
    <div class="bg-white rounded-xl shadow-2xl p-8 max-w-md w-full animate-fade-in-down">
      <h1 class="text-4xl font-extrabold text-center text-gray-800 mb-8">تسجيل الدخول</h1>
      
      <div v-if="message" :class="{'bg-red-100 border-red-400 text-red-700': messageType === 'error', 'bg-green-100 border-green-400 text-green-700': messageType === 'success'}"
           class="border px-4 py-3 rounded relative mb-6 text-center" role="alert">
        <span class="block sm:inline">{{ message }}</span>
      </div>

      <form @submit.prevent="login" class="space-y-6">
        <div>
          <label for="email" class="block text-lg font-medium text-gray-700 mb-2">البريد الإلكتروني:</label>
          <input type="email" id="email" v-model="email" required
                 class="w-full px-5 py-3 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 text-lg">
        </div>
        
        <div>
          <label for="password" class="block text-lg font-medium text-gray-700 mb-2">كلمة المرور:</label>
          <input type="password" id="password" v-model="password" required
                 class="w-full px-5 py-3 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 text-lg">
        </div>
        
        <button type="submit" :disabled="loading"
                class="w-full bg-blue-600 text-white py-3 rounded-lg text-xl font-bold hover:bg-blue-700 transition duration-300 shadow-md flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed">
          <span v-if="loading" class="animate-spin rounded-full h-7 w-7 border-b-2 border-white ml-2"></span>
          <span v-else>تسجيل الدخول</span>
        </button>
      </form>
      
      <div class="text-center mt-6">
        <p class="text-gray-600 text-lg">
          ليس لديك حساب؟
          <router-link to="/register" class="text-blue-600 hover:text-blue-800 font-semibold transition duration-300">
            إنشاء حساب جديد
          </router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const email = ref('')
const password = ref('')
const loading = ref(false)
const message = ref('')
const messageType = ref<'success' | 'error'>('success')

const login = async () => {
  loading.value = true
  message.value = ''
  try {
    const response = await fetch('/api/login', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ email: email.value, password: password.value })
    })

    const data = await response.json()

    if (response.ok) {
      localStorage.setItem('user_token', data.token)
      localStorage.setItem('user_data', JSON.stringify(data.user)) // Store user data
      message.value = data.message
      messageType.value = 'success'
      router.push('/') // Redirect to home or dashboard
    } else {
      message.value = data.message || 'فشل تسجيل الدخول. يرجى التحقق من بياناتك.'
      messageType.value = 'error'
    }
  } catch (error) {
    console.error('Login error:', error)
    message.value = 'حدث خطأ في الاتصال بالخادم. يرجى المحاولة لاحقاً.'
    messageType.value = 'error'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
@keyframes fadeInDown {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fade-in-down {
  animation: fadeInDown 0.6s ease-out forwards;
}
</style>
''',
        'ecommerce/frontend/src/views/RegisterView.vue': '''<template>
  <div class="flex items-center justify-center min-h-[calc(100vh-16rem)] p-4">
    <div class="bg-white rounded-xl shadow-2xl p-8 max-w-md w-full animate-fade-in-down">
      <h1 class="text-4xl font-extrabold text-center text-gray-800 mb-8">إنشاء حساب جديد</h1>
      
      <div v-if="message" :class="{'bg-red-100 border-red-400 text-red-700': messageType === 'error', 'bg-green-100 border-green-400 text-green-700': messageType === 'success'}"
           class="border px-4 py-3 rounded relative mb-6 text-center" role="alert">
        <span class="block sm:inline">{{ message }}</span>
      </div>

      <form @submit.prevent="register" class="space-y-6">
        <div>
          <label for="name" class="block text-lg font-medium text-gray-700 mb-2">الاسم:</label>
          <input type="text" id="name" v-model="name" required
                 class="w-full px-5 py-3 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 text-lg">
        </div>

        <div>
          <label for="email" class="block text-lg font-medium text-gray-700 mb-2">البريد الإلكتروني:</label>
          <input type="email" id="email" v-model="email" required
                 class="w-full px-5 py-3 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 text-lg">
        </div>
        
        <div>
          <label for="password" class="block text-lg font-medium text-gray-700 mb-2">كلمة المرور:</label>
          <input type="password" id="password" v-model="password" required
                 class="w-full px-5 py-3 border border-gray-300 rounded-lg shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 text-lg">
        </div>
        
        <button type="submit" :disabled="loading"
                class="w-full bg-blue-600 text-white py-3 rounded-lg text-xl font-bold hover:bg-blue-700 transition duration-300 shadow-md flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed">
          <span v-if="loading" class="animate-spin rounded-full h-7 w-7 border-b-2 border-white ml-2"></span>
          <span v-else>إنشاء الحساب</span>
        </button>
      </form>
      
      <div class="text-center mt-6">
        <p class="text-gray-600 text-lg">
          لديك حساب بالفعل؟
          <router-link to="/login" class="text-blue-600 hover:text-blue-800 font-semibold transition duration-300">
            تسجيل الدخول
          </router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const name = ref('')
const email = ref('')
const password = ref('')
const loading = ref(false)
const message = ref('')
const messageType = ref<'success' | 'error'>('success')

const register = async () => {
  loading.value = true
  message.value = ''
  try {
    const response = await fetch('/api/register', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ name: name.value, email: email.value, password: password.value })
    })

    const data = await response.json()

    if (response.ok) {
      message.value = data.message
      messageType.value = 'success'
      // Optionally redirect to login page after successful registration
      router.push('/login')
    } else {
      message.value = data.message || 'فشل إنشاء الحساب. يرجى المحاولة مرة أخرى.'
      messageType.value = 'error'
    }
  } catch (error) {
    console.error('Registration error:', error)
    message.value = 'حدث خطأ في الاتصال بالخادم. يرجى المحاولة لاحقاً.'
    messageType.value = 'error'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
@keyframes fadeInDown {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fade-in-down {
  animation: fadeInDown 0.6s ease-out forwards;
}
</style>
''',
        'ecommerce/frontend/src/views/CartView.vue': '''<template>
  <div class="container mx-auto p-4 py-8">
    <h1 class="text-4xl font-extrabold text-gray-800 mb-8 text-center">سلة التسوق</h1>
    
    <div v-if="loading" class="flex justify-center items-center h-64">
      <div class="animate-spin rounded-full h-16 w-16 border-t-4 border-b-4 border-blue-500"></div>
      <p class="text-xl text-gray-600 mr-4">جاري تحميل السلة...</p>
    </div>
    <div v-else-if="cartItems.length > 0" class="bg-white rounded-xl shadow-lg p-6 lg:p-8">
      <div class="overflow-x-auto">
        <table class="w-full text-right border-collapse">
          <thead>
            <tr class="bg-gray-100 text-gray-700 uppercase text-sm leading-normal">
              <th class="py-3 px-6 text-right">المنتج</th>
              <th class="py-3 px-6 text-right">السعر</th>
              <th class="py-3 px-6 text-center">الكمية</th>
              <th class="py-3 px-6 text-right">المجموع</th>
              <th class="py-3 px-6 text-right">الإجراءات</th>
            </tr>
          </thead>
          <tbody class="text-gray-600 text-sm font-light">
            <tr v-for="(item, index) in cartItems" :key="item.product._id" class="border-b border-gray-200 hover:bg-gray-50">
              <td class="py-4 px-6 text-right whitespace-nowrap">
                <div class="flex items-center">
                  <img :src="item.product.image_url || 'https://placehold.co/80x80'" alt="Product Image" class="w-16 h-16 rounded-md object-cover ml-4 shadow-sm">
                  <span class="font-medium text-base">{{ item.product.name }}</span>
                </div>
              </td>
              <td class="py-4 px-6 text-right text-base">{{ item.product.price.toFixed(2) }} ريال</td>
              <td class="py-4 px-6 text-center">
                <div class="flex items-center justify-center space-x-2-reverse">
                  <button @click="decreaseQuantity(index)" class="p-2 text-gray-600 hover:bg-gray-100 rounded-full">
                    <i class="fas fa-minus"></i>
                  </button>
                  <input type="number" v-model.number="item.quantity" @change="updateCartItem(item.product._id, item.quantity)"
                         min="1" max="10" class="w-16 text-center border border-gray-300 rounded-md py-1 focus:outline-none focus:border-blue-500">
                  <button @click="increaseQuantity(index)" class="p-2 text-gray-600 hover:bg-gray-100 rounded-full">
                    <i class="fas fa-plus"></i>
                  </button>
                </div>
              </td>
              <td class="py-4 px-6 text-right text-base font-semibold">{{ (item.product.price * item.quantity).toFixed(2) }} ريال</td>
              <td class="py-4 px-6 text-right">
                <button @click="removeFromCart(item.product._id)" class="bg-red-500 text-white p-2 rounded-full hover:bg-red-600 transition duration-300">
                  <i class="fas fa-trash"></i>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      
      <div class="mt-8 flex justify-between items-center bg-blue-50 p-6 rounded-lg shadow-inner">
        <span class="text-2xl font-bold text-gray-800">الإجمالي:</span>
        <span class="text-4xl font-extrabold text-blue-700">{{ cartTotal.toFixed(2) }} ريال</span>
      </div>
      
      <div class="text-left mt-8">
        <button @click="checkout" :disabled="checkoutLoading"
                class="bg-green-600 text-white py-4 px-8 rounded-lg text-2xl font-bold hover:bg-green-700 transition duration-300 shadow-xl flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed">
          <span v-if="checkoutLoading" class="animate-spin rounded-full h-8 w-8 border-b-2 border-white ml-2"></span>
          <span v-else><i class="fas fa-credit-card ml-2"></i> إتمام الشراء</span>
        </button>
      </div>
    </div>
    <div v-else class="text-center py-20 bg-white rounded-lg shadow-md">
      <i class="fas fa-shopping-cart text-gray-400 text-6xl mb-4"></i>
      <h3 class="text-2xl text-gray-600 mb-2">سلة التسوق فارغة</h3>
      <p class="text-gray-500 mb-6">لم تقم بإضافة أي منتجات إلى سلة التسوق بعد.</p>
      <router-link to="/products" class="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition duration-300">
        تسوق الآن
      </router-link>
    </div>

    <!-- Message Modal/Alert -->
    <div v-if="message" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4 animate-fade-in">
      <div class="bg-white rounded-xl shadow-2xl p-8 max-w-sm w-full relative text-center" :class="{'border-green-500 border-2': messageType === 'success', 'border-red-500 border-2': messageType === 'error'}">
        <h2 :class="{'text-green-700': messageType === 'success', 'text-red-700': messageType === 'error'}" class="text-2xl font-bold mb-4">
          {{ messageType === 'success' ? 'نجاح!' : 'خطأ!' }}
        </h2>
        <p class="text-gray-700 mb-6">{{ message }}</p>
        <button @click="message = ''" class="bg-blue-600 text-white py-2 px-6 rounded-lg hover:bg-blue-700 transition duration-300">
          حسناً
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'

interface CartItem {
  product: Product;
  quantity: number;
}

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
const cartItems = ref<CartItem[]>([])
const loading = ref(true)
const checkoutLoading = ref(false)
const message = ref('')
const messageType = ref<'success' | 'error'>('success')

const cartTotal = computed(() => {
  return cartItems.value.reduce((sum, item) => sum + (item.product.price * item.quantity), 0)
})

const fetchCartItems = async () => {
  loading.value = true
  // In a real application, you would fetch actual product details for items in cart
  // from a backend API, based on product IDs stored in local storage or user session.
  // For this example, we'll mock some data.

  const storedCart = JSON.parse(localStorage.getItem('cart') || '[]')
  
  // Simulate fetching product details for each item in the cart
  const fetchedItems: CartItem[] = []
  for (const item of storedCart) {
    try {
      const response = await fetch(`/api/products/${item.product_id}`)
      if (response.ok) {
        const productData: Product = await response.json()
        fetchedItems.push({
          product: productData,
          quantity: item.quantity
        })
      } else {
        console.error(`Failed to fetch product ${item.product_id}:`, response.statusText)
      }
    } catch (error) {
      console.error(`Error fetching product ${item.product_id}:`, error)
    }
  }
  cartItems.value = fetchedItems
  loading.value = false
}

const updateCartInLocalStorage = () => {
  const simplifiedCart = cartItems.value.map(item => ({
    product_id: item.product._id,
    quantity: item.quantity
  }))
  localStorage.setItem('cart', JSON.stringify(simplifiedCart))
}

const updateCartItem = (productId: string, newQuantity: number) => {
  const item = cartItems.value.find(i => i.product._id === productId)
  if (item) {
    item.quantity = Math.max(1, Math.min(10, newQuantity)) // Ensure quantity is between 1 and 10
    updateCartInLocalStorage()
  }
}

const increaseQuantity = (index: number) => {
  if (cartItems.value[index].quantity < 10) {
    cartItems.value[index].quantity++
    updateCartInLocalStorage()
  }
}

const decreaseQuantity = (index: number) => {
  if (cartItems.value[index].quantity > 1) {
    cartItems.value[index].quantity--
    updateCartInLocalStorage()
  } else {
    // Optionally remove if quantity becomes 0
    removeFromCart(cartItems.value[index].product._id)
  }
}

const removeFromCart = (productId: string) => {
  cartItems.value = cartItems.value.filter(item => item.product._id !== productId)
  updateCartInLocalStorage()
  message.value = 'تمت إزالة المنتج من السلة بنجاح.'
  messageType.value = 'success'
  setTimeout(() => message.value = '', 3000)
}

const checkout = async () => {
  checkoutLoading.value = true
  message.value = ''
  
  const token = localStorage.getItem('user_token')
  if (!token) {
    message.value = 'يرجى تسجيل الدخول لإتمام عملية الشراء.'
    messageType.value = 'error'
    checkoutLoading.value = false
    router.push('/login')
    return
  }

  if (cartItems.value.length === 0) {
    message.value = 'سلة التسوق فارغة، لا يمكن إتمام الشراء.'
    messageType.value = 'error'
    checkoutLoading.value = false
    return
  }

  const itemsToCheckout = cartItems.value.map(item => ({
    product_id: item.product._id,
    quantity: item.quantity
  }))

  try {
    const response = await fetch('/api/checkout', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-access-token': token
      },
      body: JSON.stringify({ cart_items: itemsToCheckout })
    })

    const data = await response.json()

    if (response.ok) {
      message.value = data.message || 'تم إتمام الشراء بنجاح!'
      messageType.value = 'success'
      cartItems.value = [] // Clear cart after successful checkout
      localStorage.removeItem('cart')
    } else {
      message.value = data.message || 'فشل إتمام الشراء. يرجى المحاولة مرة أخرى.'
      messageType.value = 'error'
    }
  } catch (error) {
    console.error('Checkout error:', error)
    message.value = 'حدث خطأ في الاتصال بالخادم. يرجى المحاولة لاحقاً.'
    messageType.value = 'error'
  } finally {
    checkoutLoading.value = false
    setTimeout(() => message.value = '', 5000)
  }
}

onMounted(() => {
  fetchCartItems()
})
</script>

<style scoped>
.space-x-2-reverse > :not([hidden]) ~ :not([hidden]) {
  margin-right: calc(0.5rem * var(--tw-space-x-reverse));
  margin-left: calc(0.5rem * (1 - var(--tw-space-x-reverse)));
}
[dir="rtl"] .space-x-2-reverse > :not([hidden]) ~ :not([hidden]) {
  --tw-space-x-reverse: 1;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}
.animate-fade-in {
  animation: fadeIn 0.3s ease-out forwards;
}
</style>
''',
        'ecommerce/frontend/src/views/AdminPanel.vue': '''<template>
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

    <!-- Message Modal/Alert -->
    <div v-if="message" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4 animate-fade-in">
      <div class="bg-white rounded-xl shadow-2xl p-8 max-w-sm w-full relative text-center" :class="{'border-green-500 border-2': messageType === 'success', 'border-red-500 border-2': messageType === 'error'}">
        <h2 :class="{'text-green-700': messageType === 'success', 'text-red-700': messageType === 'error'}" class="text-2xl font-bold mb-4">
          {{ messageType === 'success' ? 'نجاح!' : 'خطأ!' }}
        </h2>
        <p class="text-gray-700 mb-6">{{ message }}</p>
        <button @click="message = ''" class="bg-blue-600 text-white py-2 px-6 rounded-lg hover:bg-blue-700 transition duration-300">
          حسناً
        </button>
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
          <p><span class="font-semibold">المستخدم:</span> {{ selectedOrder.user_id }}</p>
          <p><span class="font-semibold">الحالة:</span> <span :class="getStatusBadgeClass(selectedOrder.status)" class="px-3 py-1 rounded-full text-sm font-semibold">{{ getStatusText(selectedOrder.status) }}</span></p>
          <p><span class="font-semibold">تاريخ الطلب:</span> {{ new Date(selectedOrder.created_at).toLocaleDateString('ar-EG', { year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit' }) }}</p>
          <p><span class="font-semibold">الإجمالي:</span> {{ selectedOrder.total.toFixed(2) }} ريال</p>
          
          <h3 class="text-xl font-bold text-gray-800 mt-6 mb-3">المنتجات في الطلب:</h3>
          <ul class="space-y-3">
            <li v-for="item in selectedOrder.items" :key="item.product_id" class="flex justify-between items-center bg-gray-50 p-3 rounded-lg">
              <span>{{ item.name }} (x{{ item.quantity }})</span>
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
}

interface Order {
  _id: string;
  user_id: string;
  items: OrderItem[];
  status: 'pending' | 'processing' | 'shipped' | 'delivered' | 'cancelled';
  total: number;
  created_at: string; // ISO string date
}

const router = useRouter()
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

const message = ref('')
const messageType = ref<'success' | 'error'>('success')

const showOrderModal = ref(false)
const selectedOrder = ref<Order | null>(null)

const getAuthHeaders = () => {
  const token = localStorage.getItem('user_token')
  if (!token) {
    // Redirect to login or show error if token is missing
    router.push('/login')
    throw new Error('No authentication token found.')
  }
  return {
    'Content-Type': 'application/json',
    'x-access-token': token
  }
}

const checkAdminStatus = () => {
  const userData = localStorage.getItem('user_data')
  if (!userData) {
    router.push('/login')
    return false
  }
  const user = JSON.parse(userData)
  if (!user.is_admin) {
    router.push('/')
    message.value = 'غير مصرح لك بالوصول إلى هذه الصفحة.'
    messageType.value = 'error'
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

    // Fetch orders
    const ordersResponse = await fetch('/api/admin/orders', { headers })
    if (!ordersResponse.ok) throw new Error('Failed to fetch orders')
    orders.value = await ordersResponse.json()
    
  } catch (error) {
    console.error('Error fetching admin data:', error)
    message.value = 'فشل تحميل بيانات لوحة التحكم.'
    messageType.value = 'error'
  } finally {
    loading.value = false
  }
}

const addProduct = async () => {
  addingProduct.value = true
  message.value = ''
  try {
    const headers = getAuthHeaders()
    const response = await fetch('/api/admin/products', {
      method: 'POST',
      headers: headers,
      body: JSON.stringify(newProduct.value)
    })

    const data = await response.json()
    if (response.ok) {
      message.value = data.message || 'تم إضافة المنتج بنجاح!'
      messageType.value = 'success'
      // Clear form
      newProduct.value = { name: '', description: '', price: 0, image_url: '', category: '' }
      fetchAdminData() // Re-fetch data to show new product (or add to list directly)
    } else {
      message.value = data.message || 'فشل إضافة المنتج.'
      messageType.value = 'error'
    }
  } catch (error) {
    console.error('Add product error:', error)
    message.value = 'حدث خطأ في الاتصال بالخادم عند إضافة المنتج.'
    messageType.value = 'error'
  } finally {
    addingProduct.value = false
    setTimeout(() => message.value = '', 3000)
  }
}

const updateOrderStatus = async (orderId: string, status: Order['status']) => {
  message.value = ''
  try {
    const headers = getAuthHeaders()
    const response = await fetch(`/api/admin/orders/${orderId}/status`, {
      method: 'PUT',
      headers: headers,
      body: JSON.stringify({ status: status })
    })

    const data = await response.json()
    if (response.ok) {
      message.value = data.message || 'تم تحديث حالة الطلب بنجاح!'
      messageType.value = 'success'
    } else {
      message.value = data.message || 'فشل تحديث حالة الطلب.'
      messageType.value = 'error'
    }
  } catch (error) {
    console.error('Update order status error:', error)
    message.value = 'حدث خطأ في الاتصال بالخادم عند تحديث حالة الطلب.'
    messageType.value = 'error'
  } finally {
    setTimeout(() => message.value = '', 3000)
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
''',
        'ecommerce/frontend/src/views/ProductsView.vue': '''<template>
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
                   @add-to-cart="handleAddToCart" @quick-view="showQuickViewModal" />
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
    <div v-if="products.length > 0" class="flex justify-center mt-12 space-x-4">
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
const products = ref<Product[]>([])
const loading = ref(true)
const currentPage = ref(1)
const perPage = 12
const searchQuery = ref(route.query.q ? String(route.query.q) : '')
const selectedCategory = ref(route.query.category ? String(route.query.category) : '')
const sortBy = ref('') // 'newest', 'price-asc', 'price-desc'

const showModal = ref(false)
const selectedProduct = ref<Product | null>(null)

const fetchProducts = async () => {
  loading.value = true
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
  // Mock cart functionality
  let cart = JSON.parse(localStorage.getItem('cart') || '[]')
  const existingItem = cart.find((item: any) => item.product_id === product._id)

  if (existingItem) {
    existingItem.quantity += 1
  } else {
    cart.push({ product_id: product._id, quantity: 1 })
  }
  localStorage.setItem('cart', JSON.stringify(cart))
  alert(`تمت إضافة ${product.name} إلى السلة! (Mock Action)`)
  showModal.value = false // Close modal after adding to cart
}

const showQuickViewModal = (product: Product) => {
  selectedProduct.value = product
  showModal.value = true
}

// Watch for query parameter changes in the URL
watch(
  () => route.query,
  (newQuery) => {
    searchQuery.value = newQuery.q ? String(newQuery.q) : '';
    selectedCategory.value = newQuery.category ? String(newQuery.category) : '';
    currentPage.value = 1; // Reset page when filters change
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
''',
        'ecommerce/frontend/src/router/index.ts': '''import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import ProductsView from '@/views/ProductsView.vue'
import ProductDetailView from '@/views/ProductDetailView.vue'
import LoginView from '@/views/LoginView.vue'
import RegisterView from '@/views/RegisterView.vue'
import CartView from '@/views/CartView.vue'
import AdminPanel from '@/views/AdminPanel.vue'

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
    // Catch-all route for 404
    {
      path: '/:catchAll(.*)',
      name: 'NotFound',
      component: () => import('@/views/NotFoundView.vue') // Create this component
    }
  ]
})

// Navigation Guard
router.beforeEach((to, from, next) => {
  const isAuthenticated = localStorage.getItem('user_token')
  const user_data = localStorage.getItem('user_data') ? JSON.parse(localStorage.getItem('user_data')!) : null
  const isAdmin = user_data ? user_data.is_admin : false

  if (to.meta.requiresAuth && !isAuthenticated) {
    next('/login') // Redirect to login if auth is required and user is not authenticated
  } else if (to.meta.requiresAdmin && !isAdmin) {
    alert('غير مصرح لك بالوصول إلى هذه الصفحة.') // Simple alert for demo
    next('/') // Redirect to home if admin access is required and user is not admin
  } else if ((to.name === 'login' || to.name === 'register') && isAuthenticated) {
    next('/') // Prevent authenticated users from going to login/register pages
  }
  else {
    next() // Proceed as normal
  }
})

export default router
''',
        'ecommerce/frontend/src/views/NotFoundView.vue': '''<template>
  <div class="flex flex-col items-center justify-center min-h-[calc(100vh-16rem)] text-center p-4">
    <i class="fas fa-exclamation-triangle text-red-500 text-8xl mb-6 animate-bounce-slow"></i>
    <h1 class="text-6xl font-extrabold text-gray-800 mb-4">404</h1>
    <h2 class="text-3xl font-semibold text-gray-700 mb-4">الصفحة غير موجودة</h2>
    <p class="text-lg text-gray-600 mb-8">عذراً، لا يمكننا العثور على الصفحة التي تبحث عنها.</p>
    <router-link to="/" class="px-8 py-4 bg-blue-600 text-white rounded-lg text-xl font-bold hover:bg-blue-700 transition duration-300 shadow-lg">
      العودة للصفحة الرئيسية
    </router-link>
  </div>
</template>

<script setup lang="ts">
// No script needed for a simple 404 page
</script>

<style scoped>
@keyframes bounceSlow {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-20px);
  }
}
.animate-bounce-slow {
  animation: bounceSlow 2s infinite ease-in-out;
}
</style>
''',
        'ecommerce/frontend/src/assets/index.css': '''/* Import Tailwind base, components, and utilities */
@tailwind base;
@tailwind components;
@tailwind utilities;

/* Custom fonts for Arabic support and better aesthetics */
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@300;400;500;700;800;900&display=swap');

body {
  font-family: 'Tajawal', sans-serif;
  direction: rtl; /* Ensure right-to-left for Arabic */
  text-align: right;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* Ensure font-awesome icons are loaded for Vue */
@import url("https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css");


/* Custom utilities or overrides */
.container {
  max-width: 1280px; /* Or a suitable max-width for your design */
  margin-left: auto;
  margin-right: auto;
}

/* Reverse for tailwind default space-x to match RTL */
/* This is important for correct spacing in RTL when using space-x-N */
[dir="rtl"] .space-x-reverse > :not([hidden]) ~ :not([hidden]) {
  margin-left: calc(var(--tw-space-x-reverse) * 0);
  margin-right: calc(var(--tw-space-x-reverse) * var(--tw-space-x-reverse));
}
[dir="rtl"] .space-x-2 > :not([hidden]) ~ :not([hidden]) {
  margin-left: calc(0.5rem * var(--tw-space-x-reverse));
  margin-right: calc(0.5rem * (1 - var(--tw-space-x-reverse)));
}
[dir="rtl"] .space-x-4 > :not([hidden]) ~ :not([hidden]) {
  margin-left: calc(1rem * var(--tw-space-x-reverse));
  margin-right: calc(1rem * (1 - var(--tw-space-x-reverse)));
}
/* Add more for other space-x values as needed */

/* General button styling (if not fully covered by Tailwind classes) */
.btn {
  @apply px-4 py-2 rounded-md font-semibold transition duration-300;
}
.btn-primary {
  @apply bg-blue-600 text-white hover:bg-blue-700;
}
.btn-outline {
  @apply border border-blue-600 text-blue-600 hover:bg-blue-600 hover:text-white;
}

/* Simple animations for components */
.animate-fade-in {
  animation: fadeIn 0.5s ease-out forwards;
}
@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}
''',
        'ecommerce/frontend/tailwind.config.ts': '''import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      animation: {
        'fade-in-up': 'fadeInUp 1s ease-out forwards',
        'float': 'float 3s ease-in-out infinite',
        'fade-in-down': 'fadeInDown 0.6s ease-out forwards',
        'bounce-slow': 'bounceSlow 2s infinite ease-in-out',
        'fade-in': 'fadeIn 0.3s ease-out forwards',
      },
      keyframes: {
        fadeInUp: {
          'from': { opacity: '0', transform: 'translateY(20px)' },
          'to': { opacity: '1', transform: 'translateY(0)' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-15px)' },
        },
        fadeInDown: {
          'from': { opacity: '0', transform: 'translateY(-20px)' },
          'to': { opacity: '1', transform: 'translateY(0)' },
        },
        bounceSlow: {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-20px)' },
        },
        fadeIn: {
          'from': { opacity: '0' },
          'to': { opacity: '1' },
        }
      },
    },
  },
  plugins: [],
}

export default config
''',
        'ecommerce/frontend/public/logo.png': 'https://placehold.co/100x100/2563EB/FFFFFF?text=Logo', # Placeholder for logo
        'ecommerce/frontend/Dockerfile.prod': '''# Stage 1: Build the Vue application
FROM node:18-alpine AS build

WORKDIR /app

# Copy package.json and install dependencies
COPY package.json ./
COPY package-lock.json ./
RUN npm install --frozen-lockfile

# Copy the rest of the frontend source code
COPY . .

# Build the Vue app for production
RUN npm run build

# Stage 2: Serve the application with Nginx
FROM nginx:alpine

# Remove default Nginx config
RUN rm /etc/nginx/conf.d/default.conf

# Copy the custom Nginx config
COPY ./nginx.conf /etc/nginx/conf.d/default.conf

# Copy the built Vue app files to Nginx's HTML directory
COPY --from=build /app/dist /usr/share/nginx/html

# Expose port 80 for web traffic
EXPOSE 80

# Command to run Nginx
CMD ["nginx", "-g", "daemon off;"]
''',
        'ecommerce/frontend/nginx.conf': '''server {
    listen 80;
    server_name localhost;

    # Serve static files from the Vue build directory
    root /usr/share/nginx/html;
    index index.html index.htm;

    # Try serving files directly, then as a directory, then fallback to index.html for Vue Router history mode
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Proxy API requests to the Flask backend service
    location /api/ {
        # 'backend' is the service name defined in docker-compose.yml
        # '5000' is the port the Flask app runs on inside its container
        proxy_pass http://backend:5000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
''',

        # Root Files
        'ecommerce/.gitignore': '''# Flask
venv/
__pycache__/
.env

# Vue.js
node_modules/
dist/
.env.local
.env.*.local

# Docker
docker-compose.override.yml
.dockerignore

# IDE specific
.idea/
.vscode/

# Logs
*.log

# Misc
*.zip
''',
        'ecommerce/docker-compose.yml': '''version: '3.8'

services:
  # Flask Backend Service
  backend:
    build:
      context: . # Build context is the root of the project
      dockerfile: backend/Dockerfile # Path to backend's Dockerfile
    container_name: flask_ecommerce_backend
    volumes:
      # Mount the backend source code for live changes during development (optional for production)
      - ./backend:/app/backend
    ports:
      - "5000:5000" # Map host port 5000 to container port 5000
    environment:
      # Load environment variables from backend/.env file
      - SECRET_KEY=${SECRET_KEY}
      - MONGO_URI=${MONGO_URI}
      - MONGO_DB_NAME=${MONGO_DB_NAME}
    depends_on:
      - mongo # Ensure mongo service starts before backend
    restart: always # Always restart if the container stops

  # Vue Frontend Service (Nginx serving static files)
  frontend:
    build:
      context: ./frontend # Build context is the frontend directory
      dockerfile: Dockerfile.prod # Path to frontend's production Dockerfile
    container_name: vue_ecommerce_frontend
    ports:
      - "80:80" # Map host port 80 to container port 80 (for web access)
    depends_on:
      - backend # Frontend depends on backend for API calls (though Nginx proxies)
    restart: always # Always restart if the container stops

  # MongoDB Database Service
  mongo:
    image: mongo:latest # Use the latest official MongoDB image
    container_name: mongodb_ecommerce
    ports:
      - "27017:27017" # Map host port 27017 to container port 27017
    volumes:
      - mongo_data:/data/db # Persist MongoDB data to a named volume
    restart: always # Always restart if the container stops

volumes:
  mongo_data: # Define the named volume for MongoDB data persistence,
```,
        'ecommerce/README.md': '''# متجر إلكتروني احترافي (Flask + Vue 3 + TypeScript + Tailwind CSS)

هذا المشروع يمثل متجراً إلكترونياً كاملاً مبنياً باستخدام أحدث التقنيات وأفضل الممارسات في تطوير الويب. يتكون المشروع من واجهة خلفية (Backend) قوية مبنية بـ Flask و Python, وواجهة أمامية (Frontend) ديناميكية وجميلة مبنية بـ Vue 3 و TypeScript و Tailwind CSS. كما يدعم المشروع النشر باستخدام Docker Compose لسهولة الإدارة والتشغيل

## التقنيات المستخدمة

**الواجهة الخلفية (Backend):**
-   **Flask:** إطار عمل ويب خفيف الوزن ومرن لبناء واجهات برمجة التطبيقات (APIs).
-   **Python:** لغة البرمجة الأساسية للواجهة الخلفية.
-   **PyMongo:** للاتصال والتفاعل مع قاعدة بيانات MongoDB.
-   **Flask-Cors:** للتعامل مع طلبات CORS من الواجهة الأمامية.
-   **PyJWT:** لإدارة مصادقة المستخدمين باستخدام JSON Web Tokens (JWT).
-   **Werkzeug:** لأمان كلمات المرور.
-   **Gunicorn:** خادم WSGI للإنتاج.

**الواجهة الأمامية (Frontend):**
-   **Vue 3:** إطار عمل Progressive JavaScript لبناء واجهات المستخدم التفاعلية.
-   **TypeScript:** لغة برمجة توفر كتابة قوية (Type safety) لتحسين جودة الشيفرة وقابلية صيانتها.
-   **Tailwind CSS:** إطار عمل CSS قائم على الفئات (Utility-first) لتصميم واجهة مستخدم سريعة وجميلة ومتجاوبة.
-   **Vue Router:** لإدارة التنقل داخل التطبيق.
-   **Vite:** أداة بناء سريعة ومُحسّنة لتطوير الواجهة الأمامية.

**البيئة والنشر:**
-   **Docker:** لتهيئة بيئة تطوير ونشر متسقة ومعزولة.
-   **Docker Compose:** لتنسيق وتشغيل الخدمات المتعددة (الواجهة الخلفة, الواجهة الأمامية قاعدة البيانات).
-   **Nginx:** خادم ويب لتقديم ملفات الواجهة الأمامية الساكنة وعمل بروكسي لطلبات الـ API.
-   **MongoDB:** قاعدة بيانات NoSQL مرنة لتخزين بيانات المنتجات المستخدمين الطلبات إلخ.

## هيكل المشروع

## كيفية التشغيل (محلياً)


### 1. تشغيل الواجهة الخلفية (Backend)

1.  **انتقل إلى مجلد الواجهة الخلفية:**
    ```bash
    cd ecommerce/backend
    ```
2.  **إنشاء وتفعيل بيئة بايثون افتراضية:**
    ```bash
    python -m venv venv
    # لنظام التشغيل Linux/macOS
    source venv/bin/activate
    # لنظام التشغيل Windows (PowerShell)
    .\venv\Scripts\Activate.ps1
    # لنظام التشغيل Windows (CMD)
    .\venv\Scripts\activate.bat
    ```
3.  **تثبيت تبعيات بايثون:**
    ```bash
    pip install -r requirements.txt
    ```
4.  **إعداد متغيرات البيئة:**
    أنشئ ملف `.env` في مجلد `ecommerce/backend/` وأضف المتغيرات التالية (يمكنك تغيير القيم):
    ```env
    SECRET_KEY=your_very_secure_and_unique_secret_key_for_jwt_and_flask_sessions
    MONGO_URI=mongodb://localhost:27017/ecommerce_db
    MONGO_DB_NAME=ecommerce_db
    ```
5.  **تشغيل خادم Flask:**
    ```bash
    flask run --host=0.0.0.0 --port=5000
    ```
    (سيتم تشغيل الخادم على `http://localhost:5000`)

### 2. تشغيل الواجهة الأمامية (Frontend)

1.  **انتقل إلى مجلد الواجهة الأمامية:**
    ```bash
    cd ecommerce/frontend
    ```
2.  **تثبيت تبعيات Node.js:**
    ```bash
    npm install
    ```
3.  **تشغيل خادم تطوير Vue:**
    ```bash
    npm run dev
    ```
    (سيتم تشغيل الواجهة الأمامية على `http://localhost:5173` افتراضياً، وستقوم بعمل بروكسي لطلبات الـ API إلى الواجهة الخلفية على 5000).

### 3. تشغيل قاعدة بيانات MongoDB

إذا لم يكن لديك MongoDB يعمل محلياً، يمكنك تشغيله بسهولة باستخدام Docker (حتى لو لم تشغل باقي التطبيق بالكامل عبر Docker Compose):

1.  **تأكد من تثبيت Docker.**
2.  **شغل حاوية MongoDB:**
    ```bash
    docker run --name mongodb_ecommerce -p 27017:27017 -d mongo
    ```
    (إذا كنت ستستخدم Docker Compose للتشغيل الكامل، فلا داعي لتشغيلها يدوياً.)

## كيفية التشغيل (باستخدام Docker Compose)

هذه هي الطريقة الموصى بها لتشغيل المشروع في بيئة متسقة ومعزولة. ستحتاج إلى تثبيت Docker و Docker Compose.

1.  **انتقل إلى مجلد المشروع الرئيسي (حيث يوجد `docker-compose.yml`):**
    ```bash
    cd ecommerce
    ```
2.  **إعداد متغيرات البيئة لـ Docker Compose:**
    أنشئ ملف `.env` في مجلد `ecommerce/` الرئيسي (بجانب `docker-compose.yml`) وأضف المتغيرات التالية:
    ```env
    SECRET_KEY=your_very_secure_and_unique_secret_key_for_jwt_and_flask_sessions
    MONGO_URI=mongodb://mongo:27017/ecommerce_db
    MONGO_DB_NAME=ecommerce_db
    ```
    ملاحظة: هذه المتغيرات سيتم استخدامها من قبل `docker-compose.yml` و`Dockerfile` الخاص بالخلفية.

3.  **بناء وتشغيل جميع الخدمات:**
    ```bash
    docker-compose up --build -d
    ```
    -   `--build`: يقوم ببناء صور Docker للواجهتين الخلفية والأمامية.
    -   `-d`: يشغل الخدمات في الخلفية (detached mode).

4.  **الوصول إلى التطبيق:**
    بمجرد أن تكون الحاويات قيد التشغيل، يمكنك الوصول إلى الواجهة الأمامية على:
    `http://localhost`

5.  **إيقاف الخدمات:**
    ```bash
    docker-compose down
    ```
    (سيوقف ويزيل الحاويات والشبكات التي أنشأها Docker Compose. البيانات في `mongo_data` ستبقى.)

## ملاحظات إضافية وتوصيات احترافية

1.  **إدارة الحالة في الواجهة الأمامية (State Management):**
    للتطبيقات الكبيرة، فكر في استخدام مكتبة إدارة الحالة مثل [Pinia](https://pinia.vuejs.org/) (الموصى بها لـ Vue 3) أو Vuex. ستساعدك على إدارة حالة السلة، حالة المصادقة، وبيانات المستخدمين والمنتجات بشكل مركزي ومنظم.

2.  **التحقق من صحة البيانات (Validation):**
    -   **الواجهة الخلفية:** على الرغم من أن Flask يوفر أدوات أساسية، إلا أنه يفضل استخدام مكتبات مثل [Marshmallow](https://marshmallow.readthedocs.io/) أو [Pydantic](https://pydantic-docs.helpmanual.io/) للتحقق من صحة البيانات الواردة في طلبات الـ API بشكل صارم وتحديد Schemas للبيانات.
    -   **الواجهة الأمامية:** قم بإضافة المزيد من التحقق من صحة الإدخال (Client-side validation) باستخدام مكتبات مثل [VeeValidate](https://vee-validate.logaretm.com/v4/).

3.  **معالجة الأخطاء (Error Handling):**
    قم بتنفيذ معالجة أخطاء أكثر شمولاً على كل من الواجهة الأمامية والخلفية. على سبيل المثال، إرسال رسائل خطأ مفيدة من الـ API، وعرض تنبيهات جذابة للمستخدم على الواجهة الأمامية بدلاً من مجرد `console.error`.

4.  **التدويل (Internationalization - i18n):**
    إذا كنت تخطط لدعم لغات متعددة (مثل العربية والإنجليزية)، فابدأ في التفكير في مكتبة i18n لـ Vue ([vue-i18n](https://vue-i18n.intlify.dev/)) وقم بتخزين النصوص في ملفات منفصلة.

5.  **التحسين والأداء (Optimization & Performance):**
    -   **الواجهة الأمامية:** استخدم ميزات Vite المدمجة للتحسين (مثل تقسيم الشيفرة Code Splitting) لتقليل حجم حزمة JavaScript.
    -   **الواجهة الخلفية:** لتحسين أداء قاعدة البيانات، تأكد من وجود الفهارس (Indexes) المناسبة على الحقول التي تستخدمها في الاستعلامات (مثل `email` للمستخدمين، `category` للمنتجات).

6.  **تعبئة قاعدة البيانات الأولية (Seeding):**
    قد ترغب في إنشاء سكريبت صغير لتعبئة قاعدة البيانات ببعض المنتجات والبيانات التجريبية تلقائياً عند تشغيل المشروع لأول مرة، لتسهيل عملية التطوير والاختبار.

7.  **أمن التطبيق (Security):**
    -   تأكد من أن `SECRET_KEY` الخاص بك عشوائي ومعقد للغاية ولا يتم مشاركته علناً.
    -   استخدم HTTPS في بيئة الإنتاج.
    -   راجع سياسات أمان CORS بعناية.
    -   احمِ المسارات الإدارية بشكل صارم.

8.  **اختبارات الوحدة والتكامل (Unit & Integration Tests):**
    لضمان جودة الشيفرة، اكتب اختبارات للواجهة الخلفية (مثل `pytest` لـ Flask) وللواجهة الأمامية (مثل `Vitest` لـ Vue).

أتمنى لك كل التوفيق في بناء مشروعك. أنا هنا لأي استفسارات أو تعديلات تحتاجها في المستقبل!

