import os
import zipfile

# إنشاء هيكل المجلدات
def create_directory_structure():
    directories = [
        'ecommerce',
        'ecommerce/static',
        'ecommerce/static/css',
        'ecommerce/static/js',
        'ecommerce/static/img',
        'ecommerce/templates',
        'ecommerce/templates/partials'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"تم إنشاء المجلد: {directory}")

# محتوى الملفات
files_content = {
    'ecommerce/app.py': '''from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from models import Product, User, Order
from bson.objectid import ObjectId
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
import os

app = Flask(__name__)
app.config.from_object(Config)

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'يرجى تسجيل الدخول للوصول إلى هذه الصفحة'
login_manager.login_message_category = 'error'

# Initialize models
product_model = Product()
user_model = User()
order_model = Order()

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.email = user_data['email']
        self.name = user_data['name']
        self.is_admin = user_data.get('is_admin', False)

@login_manager.user_loader
def load_user(user_id):
    user_data = user_model.get_by_id(user_id)
    if user_data:
        return User(user_data)
    return None

# Context processor to make current_user available in all templates
@app.context_processor
def inject_user():
    return dict(current_user=current_user)

@app.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    per_page = 12
    skip = (page - 1) * per_page
    products = product_model.get_all(limit=per_page, skip=skip)
    return render_template('index.html', products=products, page=page)

@app.route('/search')
def search():
    query = request.args.get('q', '')
    products = product_model.search(query)
    return render_template('partials/products.html', products=products, query=query)

@app.route('/category/<category>')
def category_products(category):
    products = product_model.get_by_category(category)
    return render_template('partials/products.html', products=products)

@app.route('/filter')
def filter_products():
    sort_by = request.args.get('sort', 'default')
    products = product_model.get_all()
    
    if sort_by == 'price-low':
        products = sorted(products, key=lambda x: x['price'])
    elif sort_by == 'price-high':
        products = sorted(products, key=lambda x: x['price'], reverse=True)
    elif sort_by == 'newest':
        products = sorted(products, key=lambda x: x.get('_id'), reverse=True)
    
    return render_template('partials/products.html', products=products)

@app.route('/product/<product_id>')
def product_detail(product_id):
    product = product_model.get_by_id(product_id)
    if not product:
        flash('المنتج غير موجود', 'error')
        return redirect(url_for('index'))
    
    related_products = product_model.get_related_products(
        product_id, 
        product.get('category', '')
    )
    return render_template('product.html', product=product, related_products=related_products)

@app.route('/product/quick/<product_id>')
def product_quick_view(product_id):
    product = product_model.get_by_id(product_id)
    return render_template('partials/product_quick_view.html', product=product)

@app.route('/add_to_cart', methods=['POST'])
@login_required
def add_to_cart():
    product_id = request.form.get('product_id')
    quantity = int(request.form.get('quantity', 1))
    
    if 'cart' not in session:
        session['cart'] = []
    
    # Check if product already in cart
    for item in session['cart']:
        if item['product_id'] == product_id:
            item['quantity'] += quantity
            session.modified = True
            flash('تم تحديث الكمية في السلة', 'success')
            return redirect(url_for('index'))
    
    session['cart'].append({
        'product_id': product_id,
        'quantity': quantity
    })
    session.modified = True
    
    flash('تمت إضافة المنتج إلى سلة التسوق', 'success')
    return redirect(url_for('index'))

@app.route('/cart')
@login_required
def cart():
    cart_items = []
    total = 0
    
    if 'cart' in session:
        for item in session['cart']:
            product = product_model.get_by_id(item['product_id'])
            if product:
                item_total = product['price'] * item['quantity']
                total += item_total
                cart_items.append({
                    'product': product,
                    'quantity': item['quantity'],
                    'total': item_total
                })
    
    return render_template('cart.html', cart_items=cart_items, total=total)

@app.route('/update_cart', methods=['POST'])
@login_required
def update_cart():
    product_id = request.form.get('product_id')
    quantity = int(request.form.get('quantity', 1))
    
    if 'cart' in session:
        for item in session['cart']:
            if item['product_id'] == product_id:
                if quantity <= 0:
                    session['cart'].remove(item)
                else:
                    item['quantity'] = quantity
                session.modified = True
                break
    
    return redirect(url_for('cart'))

@app.route('/remove_from_cart', methods=['POST'])
@login_required
def remove_from_cart():
    product_id = request.form.get('product_id')
    
    if 'cart' in session:
        session['cart'] = [item for item in session['cart'] if item['product_id'] != product_id]
        session.modified = True
    
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['POST'])
@login_required
def checkout():
    if 'cart' not in session or not session['cart']:
        flash('سلة التسوق فارغة', 'error')
        return redirect(url_for('cart'))
    
    order_data = {
        'user_id': ObjectId(current_user.id),
        'items': session['cart'],
        'status': 'pending',
        'total': 0
    }
    
    # Calculate total
    for item in session['cart']:
        product = product_model.get_by_id(item['product_id'])
        if product:
            order_data['total'] += product['price'] * item['quantity']
    
    order_model.create(order_data)
    session['cart'] = []
    session.modified = True
    
    flash('تم إنشاء الطلب بنجاح', 'success')
    return redirect(url_for('index'))

@app.route('/orders')
@login_required
def orders():
    orders = order_model.get_by_user(current_user.id)
    return render_template('orders.html', orders=orders)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user_data = user_model.get_by_email(email)
        if user_data and check_password_hash(user_data['password'], password):
            user = User(user_data)
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('البريد الإلكتروني أو كلمة المرور غير صحيحة', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if user_model.get_by_email(email):
            flash('البريد الإلكتروني مستخدم بالفعل', 'error')
            return render_template('register.html')
        
        hashed_password = generate_password_hash(password)
        user_model.create({
            'name': name,
            'email': email,
            'password': hashed_password,
            'is_admin': False
        })
        
        flash('تم إنشاء الحساب بنجاح', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# Admin routes
@app.route('/admin')
@login_required
def admin():
    if not current_user.is_admin:
        flash('غير مصرح لك بالوصول', 'error')
        return redirect(url_for('index'))
    
    products = product_model.get_all()
    orders = order_model.get_all()
    return render_template('admin.html', products=products, orders=orders)

@app.route('/admin/add_product', methods=['POST'])
@login_required
def add_product():
    if not current_user.is_admin:
        return jsonify({'error': 'غير مصرح'}), 403
    
    product_data = {
        'name': request.form.get('name'),
        'description': request.form.get('description'),
        'price': float(request.form.get('price')),
        'image_url': request.form.get('image_url'),
        'category': request.form.get('category')
    }
    
    product_model.create(product_data)
    flash('تمت إضافة المنتج بنجاح', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/update_order_status', methods=['POST'])
@login_required
def update_order_status():
    if not current_user.is_admin:
        return jsonify({'error': 'غير مصرح'}), 403
    
    order_id = request.form.get('order_id')
    status = request.form.get('status')
    
    order_model.update_status(order_id, status)
    flash('تم تحديث حالة الطلب', 'success')
    return redirect(url_for('admin'))

@app.route('/newsletter', methods=['POST'])
def newsletter_subscribe():
    email = request.form.get('email')
    # هنا يمكنك حفظ البريد الإلكتروني في قاعدة البيانات
    return '<div class="alert alert-success">شكراً لاشتراكك في نشرتنا البريدية!</div>'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
''',

    'ecommerce/config.py': '''import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key')
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/ecommerce')
    SESSION_TYPE = 'filesystem'
    PERMANENT_SESSION_LIFETIME = 1800  # 30 minutes
''',

    'ecommerce/models.py': '''from pymongo import MongoClient
from bson.objectid import ObjectId
import os
from dotenv import load_dotenv

load_dotenv()

class Database:
    def __init__(self):
        mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017/ecommerce')
        print(f"Connecting to MongoDB at: {mongo_uri}")
        
        try:
            self.client = MongoClient(mongo_uri)
            # Test connection
            self.client.admin.command('ping')
            print("MongoDB connection successful!")
        except Exception as e:
            print(f"MongoDB connection failed: {e}")
            raise
        
        self.db = self.client['ecommerce']
        
    def get_collection(self, name):
        return self.db[name]

db = Database()

class Product:
    def __init__(self):
        self.collection = db.get_collection('products')
    
    def create(self, data):
        return self.collection.insert_one(data)
    
    def get_all(self, limit=None, skip=0):
        if limit:
            return list(self.collection.find().skip(skip).limit(limit))
        return list(self.collection.find())
    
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
    
    def get_by_category(self, category):
        return list(self.collection.find({'category': category}))
    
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

    'ecommerce/requirements.txt': '''Flask==2.3.3
pymongo==4.5.0
python-dotenv==1.0.0
Flask-Login==0.6.3
gunicorn==21.2.0
''',

    'ecommerce/.env': '''MONGO_URI=mongodb://localhost:27017/ecommerce
SECRET_KEY=your-super-secret-key-here
''',

    'ecommerce/static/css/style.css': '''@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@300;400;500;700&display=swap');

:root {
    --primary-color: #2c3e50;
    --secondary-color: #3498db;
    --success-color: #27ae60;
    --danger-color: #e74c3c;
    --warning-color: #f39c12;
    --light-color: #ecf0f1;
    --dark-color: #2c3e50;
    --gray-color: #95a5a6;
    --gradient-1: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    --gradient-2: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Tajawal', sans-serif;
    background-color: #f8f9fa;
    color: #333;
    line-height: 1.6;
}

/* Header */
header {
    background-color: var(--primary-color);
    color: white;
    padding: 1rem 0;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    position: sticky;
    top: 0;
    z-index: 1000;
}

nav {
    display: flex;
    justify-content: space-between;
    align-items: center;
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 2rem;
}

.logo {
    display: flex;
    align-items: center;
    font-size: 1.8rem;
    font-weight: bold;
    color: white;
    text-decoration: none;
}

.logo img {
    height: 40px;
    margin-left: 10px;
}

.nav-links {
    display: flex;
    list-style: none;
    gap: 1.5rem;
}

.nav-links a {
    color: white;
    text-decoration: none;
    padding: 0.5rem 1rem;
    border-radius: 5px;
    transition: background-color 0.3s;
    position: relative;
}

.nav-links a:hover {
    background-color: var(--secondary-color);
}

.cart-count {
    position: absolute;
    top: -8px;
    right: -8px;
    background: var(--danger-color);
    color: white;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.8rem;
    font-weight: bold;
}

/* Search Bar */
.search-container {
    flex: 1;
    max-width: 500px;
    margin: 0 2rem;
}

.search-form {
    display: flex;
    position: relative;
}

.search-input {
    width: 100%;
    padding: 0.8rem 1rem;
    border: none;
    border-radius: 25px;
    font-size: 1rem;
    outline: none;
}

.search-btn {
    position: absolute;
    left: 5px;
    top: 50%;
    transform: translateY(-50%);
    background: var(--secondary-color);
    color: white;
    border: none;
    padding: 0.5rem 1rem;
    border-radius: 20px;
    cursor: pointer;
    transition: background-color 0.3s;
}

.search-btn:hover {
    background: #2980b9;
}

/* Main Container */
.container {
    max-width: 1200px;
    margin: 2rem auto;
    padding: 0 2rem;
}

/* Hero Section */
.hero-section {
    display: flex;
    align-items: center;
    background: var(--gradient-1);
    color: white;
    padding: 4rem 0;
    border-radius: 0 0 50px 50px;
    margin-bottom: 3rem;
    overflow: hidden;
}

.hero-content {
    flex: 1;
    padding: 0 2rem;
    z-index: 2;
}

.hero-title {
    font-size: 3rem;
    font-weight: bold;
    margin-bottom: 1rem;
    animation: fadeInUp 1s ease;
}

.hero-subtitle {
    font-size: 1.5rem;
    margin-bottom: 2rem;
    opacity: 0.9;
    animation: fadeInUp 1s ease 0.2s;
    animation-fill-mode: both;
}

.hero-buttons {
    display: flex;
    gap: 1rem;
    animation: fadeInUp 1s ease 0.4s;
    animation-fill-mode: both;
}

.hero-image {
    flex: 1;
    display: flex;
    justify-content: center;
    align-items: center;
}

.hero-image img {
    max-width: 100%;
    height: auto;
    animation: float 3s ease-in-out infinite;
}

/* Categories Section */
.categories-section {
    padding: 3rem 0;
    background: white;
    border-radius: 20px;
    margin-bottom: 3rem;
    box-shadow: 0 10px 30px rgba(0,0,0,0.05);
}

.categories-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 2rem;
    margin-top: 2rem;
}

.category-card {
    text-align: center;
    padding: 2rem;
    border-radius: 15px;
    transition: all 0.3s;
    cursor: pointer;
}

.category-card:hover {
    transform: translateY(-10px);
    box-shadow: 0 15px 30px rgba(0,0,0,0.1);
}

.category-icon {
    width: 80px;
    height: 80px;
    background: var(--gradient-1);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 1rem;
    font-size: 2rem;
    color: white;
}

.category-card h3 {
    color: var(--dark-color);
    font-weight: 600;
}

/* Products Section */
.products-section {
    padding: 3rem 0;
}

.section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 2rem;
    flex-wrap: wrap;
    gap: 1rem;
}

.section-title {
    font-size: 2rem;
    color: var(--dark-color);
    position: relative;
    padding-bottom: 0.5rem;
}

.section-title::after {
    content: '';
    position: absolute;
    bottom: 0;
    right: 0;
    width: 60px;
    height: 4px;
    background: var(--secondary-color);
    border-radius: 2px;
}

.filter-options {
    display: flex;
    gap: 1rem;
}

.form-select {
    padding: 0.8rem 1.2rem;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    background: white;
    font-size: 1rem;
    cursor: pointer;
    transition: border-color 0.3s;
}

.form-select:focus {
    outline: none;
    border-color: var(--secondary-color);
}

/* Products Grid */
.products-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 2rem;
    margin-top: 2rem;
}

.product-card {
    background: white;
    border-radius: 15px;
    overflow: hidden;
    box-shadow: 0 5px 15px rgba(0,0,0,0.08);
    transition: all 0.3s;
    position: relative;
}

.product-card:hover {
    transform: translateY(-10px);
    box-shadow: 0 15px 30px rgba(0,0,0,0.15);
}

.product-image-container {
    position: relative;
    overflow: hidden;
}

.product-image {
    width: 100%;
    height: 250px;
    object-fit: cover;
    transition: transform 0.5s;
}

.product-card:hover .product-image {
    transform: scale(1.1);
}

.product-badge {
    position: absolute;
    top: 10px;
    right: 10px;
    background: var(--danger-color);
    color: white;
    padding: 0.3rem 0.8rem;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: bold;
    z-index: 1;
}

.product-actions {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    display: flex;
    gap: 0.5rem;
    opacity: 0;
    transition: opacity 0.3s;
}

.product-card:hover .product-actions {
    opacity: 1;
}

.action-btn {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: white;
    border: none;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.3s;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.action-btn:hover {
    background: var(--secondary-color);
    color: white;
    transform: scale(1.1);
}

.product-info {
    padding: 1.5rem;
}

.product-category {
    color: var(--gray-color);
    font-size: 0.9rem;
    margin-bottom: 0.5rem;
}

.product-name {
    font-size: 1.2rem;
    font-weight: bold;
    margin-bottom: 0.5rem;
    color: var(--dark-color);
}

.product-name a {
    color: inherit;
    text-decoration: none;
}

.product-rating {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    margin: 0.5rem 0;
    color: #ffc107;
}

.product-rating span {
    color: var(--gray-color);
    font-size: 0.9rem;
}

.product-price {
    color: var(--danger-color);
    font-size: 1.4rem;
    font-weight: bold;
    margin-bottom: 1rem;
}

.old-price {
    text-decoration: line-through;
    color: var(--gray-color);
    font-size: 0.9rem;
    margin-right: 0.5rem;
}

.currency {
    font-size: 0.9rem;
    font-weight: normal;
}

.product-buttons {
    display: flex;
    gap: 0.5rem;
    margin-top: 1rem;
}

.add-to-cart-form {
    flex: 1;
}

.add-to-cart-form button {
    width: 100%;
}

/* Buttons */
.btn {
    display: inline-block;
    padding: 0.8rem 1.5rem;
    background-color: var(--secondary-color);
    color: white;
    text-decoration: none;
    border-radius: 8px;
    border: none;
    cursor: pointer;
    transition: all 0.3s;
    font-weight: 500;
    text-align: center;
    font-size: 1rem;
}

.btn:hover {
    background-color: #2980b9;
    transform: translateY(-2px);
    box-shadow: 0 5px 10px rgba(0,0,0,0.1);
}

.btn-lg {
    padding: 1rem 2rem;
    font-size: 1.1rem;
}

.btn-sm {
    padding: 0.5rem 1rem;
    font-size: 0.9rem;
}

.btn-primary {
    background-color: var(--secondary-color);
}

.btn-primary:hover {
    background-color: #2980b9;
}

.btn-danger {
    background-color: var(--danger-color);
}

.btn-danger:hover {
    background-color: #c0392b;
}

.btn-success {
    background-color: var(--success-color);
}

.btn-success:hover {
    background-color: #229954;
}

.btn-outline {
    background: transparent;
    border: 2px solid var(--secondary-color);
    color: var(--secondary-color);
}

.btn-outline:hover {
    background: var(--secondary-color);
    color: white;
}

/* Forms */
.form-container {
    max-width: 600px;
    margin: 3rem auto;
    background: white;
    padding: 2.5rem;
    border-radius: 15px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.1);
}

.form-container h1 {
    text-align: center;
    margin-bottom: 2rem;
    color: var(--dark-color);
}

.form-group {
    margin-bottom: 1.8rem;
}

.form-group label {
    display: block;
    margin-bottom: 0.8rem;
    font-weight: 500;
    color: var(--dark-color);
}

.form-control {
    width: 100%;
    padding: 0.8rem 1.2rem;
    border: 2px solid #e0e0e0;
    border-radius: 8px;
    font-size: 1rem;
    transition: border-color 0.3s;
    font-family: 'Tajawal', sans-serif;
}

.form-control:focus {
    outline: none;
    border-color: var(--secondary-color);
}

textarea.form-control {
    resize: vertical;
    min-height: 120px;
}

/* Cart */
.cart-table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 2rem;
    background: white;
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 5px 15px rgba(0,0,0,0.08);
}

.cart-table th,
.cart-table td {
    padding: 1.2rem;
    text-align: right;
    border-bottom: 1px solid #f0f0f0;
}

.cart-table th {
    background-color: var(--light-color);
    font-weight: 600;
    color: var(--dark-color);
}

.cart-table img {
    width: 80px;
    height: 80px;
    object-fit: cover;
    border-radius: 8px;
}

.cart-total {
    text-align: left;
    margin-top: 2rem;
    font-size: 1.8rem;
    font-weight: bold;
    color: var(--dark-color);
}

/* Alerts */
.alert {
    padding: 1rem 1.5rem;
    margin-bottom: 1.5rem;
    border-radius: 8px;
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.alert-success {
    background-color: #d4edda;
    color: #155724;
    border: 1px solid #c3e6cb;
}

.alert-error {
    background-color: #f8d7da;
    color: #721c24;
    border: 1px solid #f5c6cb;
}

.alert-warning {
    background-color: #fff3cd;
    color: #856404;
    border: 1px solid #ffeaa7;
}

/* Pagination */
.pagination {
    display: flex;
    justify-content: center;
    gap: 0.5rem;
    margin-top: 3rem;
}

.page-link {
    padding: 0.8rem 1.2rem;
    background: white;
    color: var(--dark-color);
    text-decoration: none;
    border-radius: 8px;
    transition: all 0.3s;
    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
}

.page-link:hover {
    background: var(--secondary-color);
    color: white;
}

.page-link.active {
    background: var(--secondary-color);
    color: white;
}

/* Newsletter Section */
.newsletter-section {
    background: var(--gradient-1);
    color: white;
    padding: 3rem 0;
    border-radius: 50px 50px 0 0;
    margin-top: 3rem;
}

.newsletter-content {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 2rem;
}

.newsletter-info h3 {
    font-size: 1.8rem;
    margin-bottom: 0.5rem;
}

.newsletter-form {
    display: flex;
    gap: 0.5rem;
    flex: 1;
    max-width: 500px;
}

.newsletter-form input {
    flex: 1;
    padding: 1rem 1.5rem;
    border: none;
    border-radius: 50px;
    font-size: 1rem;
}

.newsletter-form button {
    padding: 1rem 2rem;
    border-radius: 50px;
    font-weight: 600;
}

/* Modals */
.modal {
    display: none;
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0,0,0,0.5);
    z-index: 2000;
    align-items: center;
    justify-content: center;
}

.modal.show {
    display: flex;
}

.modal-content {
    background: white;
    border-radius: 15px;
    padding: 2rem;
    max-width: 600px;
    width: 90%;
    max-height: 90vh;
    overflow-y: auto;
    position: relative;
}

.modal-close {
    position: absolute;
    top: 1rem;
    left: 1rem;
    background: none;
    border: none;
    font-size: 1.5rem;
    cursor: pointer;
    color: var(--gray-color);
}

/* No Products */
.no-products {
    text-align: center;
    padding: 4rem 2rem;
    color: var(--gray-color);
}

.no-products i {
    font-size: 4rem;
    margin-bottom: 1rem;
    opacity: 0.5;
}

.no-products h3 {
    font-size: 1.5rem;
    margin-bottom: 0.5rem;
}

/* Footer */
footer {
    background-color: var(--dark-color);
    color: white;
    text-align: center;
    padding: 3rem 0;
    margin-top: 5rem;
}

.footer-content {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 2rem;
}

.footer-links {
    display: flex;
    justify-content: center;
    gap: 2rem;
    margin-bottom: 2rem;
}

.footer-links a {
    color: white;
    text-decoration: none;
    transition: color 0.3s;
}

.footer-links a:hover {
    color: var(--secondary-color);
}

/* Animations */
@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(30px);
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
        transform: translateY(-20px);
    }
}

/* HTMX Indicators */
.htmx-indicator {
    display: none;
}

.htmx-request .htmx-indicator {
    display: inline-block;
}

.htmx-request.htmx-indicator {
    display: inline-block;
}

/* Loading Spinner */
.loading-spinner {
    display: inline-block;
    width: 20px;
    height: 20px;
    border: 3px solid rgba(255,255,255,.3);
    border-radius: 50%;
    border-top-color: white;
    animation: spin 1s ease-in-out infinite;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}

/* Responsive */
@media (max-width: 768px) {
    .nav-links {
        flex-direction: column;
        gap: 0.5rem;
    }
    
    .search-container {
        margin: 1rem 0;
        order: 3;
        width: 100%;
    }
    
    nav {
        flex-direction: column;
        align-items: flex-start;
    }
    
    .hero-section {
        flex-direction: column;
        text-align: center;
        padding: 2rem 0;
    }
    
    .hero-title {
        font-size: 2rem;
    }
    
    .hero-subtitle {
        font-size: 1.2rem;
    }
    
    .hero-buttons {
        justify-content: center;
    }
    
    .hero-image {
        margin-top: 2rem;
    }
    
    .section-header {
        flex-direction: column;
        align-items: flex-start;
    }
    
    .newsletter-content {
        flex-direction: column;
        text-align: center;
    }
    
    .newsletter-form {
        width: 100%;
    }
    
    .products-grid {
        grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
        gap: 1rem;
    }
    
    .form-container {
        padding: 1.5rem;
    }
    
    .cart-table {
        font-size: 0.9rem;
    }
    
    .cart-table th,
    .cart-table td {
        padding: 0.8rem;
    }
}
''',

    'ecommerce/static/js/script.js': '''// Cart count update
document.addEventListener('DOMContentLoaded', function() {
    const cartCount = document.querySelector('.cart-count');
    if (cartCount) {
        const count = cartCount.textContent;
        if (count > 0) {
            cartCount.style.display = 'inline-block';
        }
    }
});

// Modal close functionality
document.addEventListener('click', function(e) {
    if (e.target.classList.contains('modal')) {
        e.target.classList.remove('show');
    }
});

// HTMX event handlers
document.addEventListener('htmx:afterRequest', function(evt) {
    if (evt.detail.target.id === 'cart-modal') {
        evt.detail.target.classList.add('show');
    }
    if (evt.detail.target.id === 'auth-modal') {
        evt.detail.target.classList.add('show');
    }
    if (evt.detail.target.id === 'product-modal') {
        evt.detail.target.classList.add('show');
    }
});

// Add to cart animation
document.addEventListener('htmx:afterSwap', function(evt) {
    if (evt.detail.target.classList.contains('add-to-cart-form')) {
        const button = evt.detail.target.querySelector('button');
        const originalText = button.innerHTML;
        button.innerHTML = '<i class="fas fa-check"></i> تمت الإضافة';
        button.disabled = true;
        
        setTimeout(() => {
            button.innerHTML = originalText;
            button.disabled = false;
        }, 2000);
    }
});

// Newsletter form
document.addEventListener('htmx:afterRequest', function(evt) {
    if (evt.detail.target.id === 'newsletter-message') {
        const form = document.querySelector('.newsletter-form');
        form.reset();
    }
});

// Product page scripts
document.addEventListener('DOMContentLoaded', function() {
    // Product image gallery
    const thumbnails = document.querySelectorAll('.thumbnail');
    const mainImage = document.getElementById('mainProductImage');
    
    if (thumbnails && mainImage) {
        thumbnails.forEach(thumb => {
            thumb.addEventListener('click', function() {
                const newSrc = this.src.replace('100x100', '600x600');
                mainImage.src = newSrc;
                
                thumbnails.forEach(t => t.classList.remove('active'));
                this.classList.add('active');
            });
        });
    }
    
    // Quantity selector
    const decreaseBtn = document.getElementById('decreaseQty');
    const increaseBtn = document.getElementById('increaseQty');
    const quantityInput = document.getElementById('quantity');
    const cartQuantity = document.getElementById('cartQuantity');
    
    if (decreaseBtn && increaseBtn && quantityInput && cartQuantity) {
        decreaseBtn.addEventListener('click', function() {
            let value = parseInt(quantityInput.value);
            if (value > 1) {
                value--;
                quantityInput.value = value;
                cartQuantity.value = value;
            }
        });
        
        increaseBtn.addEventListener('click', function() {
            let value = parseInt(quantityInput.value);
            if (value < 10) {
                value++;
                quantityInput.value = value;
                cartQuantity.value = value;
            }
        });
        
        quantityInput.addEventListener('change', function() {
            let value = parseInt(this.value);
            if (isNaN(value) || value < 1) value = 1;
            if (value > 10) value = 10;
            this.value = value;
            cartQuantity.value = value;
        });
    }
    
    // Product tabs
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabPanes = document.querySelectorAll('.tab-pane');
    
    if (tabBtns && tabPanes) {
        tabBtns.forEach(btn => {
            btn.addEventListener('click', function() {
                const targetTab = this.getAttribute('data-tab');
                
                tabBtns.forEach(b => b.classList.remove('active'));
                tabPanes.forEach(p => p.classList.remove('active'));
                
                this.classList.add('active');
                document.getElementById(targetTab).classList.add('active');
            });
        });
    }
});
''',

    'ecommerce/templates/base.html': '''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}متجر إلكتروني{% endblock %}</title>
    
    <!-- HTMX -->
    <script src="https://unpkg.com/htmx.org@1.9.6"></script>
    <script src="https://unpkg.com/htmx.org/dist/ext/ws.js"></script>
    
    <!-- Styles -->
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    
    <!-- HTMX Config -->
    <script>
        htmx.config.globalViewTransitions = true;
        htmx.config.useTemplateFragments = true;
    </script>
</head>
<body>
    <header>
        <nav>
            <a href="{{ url_for('index') }}" class="logo">
                <img src="{{ url_for('static', filename='img/logo.png') }}" alt="متجرنا">
                متجرنا
            </a>
            
            <div class="search-container">
                <form class="search-form" hx-get="{{ url_for('search') }}" hx-target="#products-container" hx-trigger="keyup changed delay:500ms">
                    <input type="text" name="q" class="search-input" placeholder="ابحث عن منتج...">
                    <button type="submit" class="search-btn">
                        <i class="fas fa-search"></i>
                    </button>
                </form>
            </div>
            
            <ul class="nav-links">
                <li><a href="{{ url_for('index') }}">الرئيسية</a></li>
                {% if current_user and current_user.is_authenticated %}
                    <li>
                        <a href="{{ url_for('cart') }}" hx-get="{{ url_for('cart') }}" hx-target="#cart-modal" hx-trigger="click">
                            <i class="fas fa-shopping-cart"></i>
                            السلة
                            {% if session.cart and session.cart|length > 0 %}
                                <span class="cart-count">{{ session.cart|length }}</span>
                            {% endif %}
                        </a>
                    </li>
                    {% if current_user.is_admin %}
                        <li><a href="{{ url_for('admin') }}">لوحة التحكم</a></li>
                    {% endif %}
                    <li><a href="{{ url_for('logout') }}">تسجيل الخروج</a></li>
                {% else %}
                    <li><a href="{{ url_for('login') }}" hx-get="{{ url_for('login') }}" hx-target="#auth-modal" hx-trigger="click">تسجيل الدخول</a></li>
                    <li><a href="{{ url_for('register') }}" hx-get="{{ url_for('register') }}" hx-target="#auth-modal" hx-trigger="click">إنشاء حساب</a></li>
                {% endif %}
            </ul>
        </nav>
    </header>

    <main class="container">
        {% include 'partials/alerts.html' %}
        {% block content %}{% endblock %}
    </main>

    <!-- Modals -->
    <div id="cart-modal" class="modal"></div>
    <div id="auth-modal" class="modal"></div>
    <div id="product-modal" class="modal"></div>

    <footer>
        <div class="footer-content">
            <div class="footer-links">
                <a href="#">من نحن</a>
                <a href="#">اتصل بنا</a>
                <a href="#">الشروط والأحكام</a>
                <a href="#">سياسة الخصوصية</a>
            </div>
            <p>&copy; 2023 متجر إلكتروني. جميع الحقوق محفوظة</p>
        </div>
    </footer>

    <script src="{{ url_for('static', filename='js/script.js') }}"></script>
</body>
</html>''',

    'ecommerce/templates/index.html': '''{% extends "base.html" %}

{% block title %}الرئيسية - متجرنا{% endblock %}

{% block content %}
<!-- Hero Section -->
<section class="hero-section">
    <div class="hero-content">
        <h1 class="hero-title">مرحباً بك في متجرنا</h1>
        <p class="hero-subtitle">أفضل المنتجات بأفضل الأسعار</p>
        <div class="hero-buttons">
            <a href="#products" class="btn btn-lg btn-primary">تسوق الآن</a>
            <a href="#offers" class="btn btn-lg btn-outline">عروض خاصة</a>
        </div>
    </div>
    <div class="hero-image">
        <img src="https://images.unsplash.com/photo-1607082348824-0a96f2a4b9da?ixlib=rb-4.0.3" alt="Shopping">
    </div>
</section>

<!-- Featured Categories -->
<section class="categories-section">
    <div class="container">
        <h2 class="section-title">الفئات المميزة</h2>
        <div class="categories-grid">
            <div class="category-card" hx-get="{{ url_for('category_products', category='electronics') }}" hx-target="#products-container">
                <div class="category-icon">
                    <i class="fas fa-mobile-alt"></i>
                </div>
                <h3>إلكترونيات</h3>
            </div>
            <div class="category-card" hx-get="{{ url_for('category_products', category='clothing') }}" hx-target="#products-container">
                <div class="category-icon">
                    <i class="fas fa-tshirt"></i>
                </div>
                <h3>ملابس</h3>
            </div>
            <div class="category-card" hx-get="{{ url_for('category_products', category='furniture') }}" hx-target="#products-container">
                <div class="category-icon">
                    <i class="fas fa-home"></i>
                </div>
                <h3>أثاث</h3>
            </div>
            <div class="category-card" hx-get="{{ url_for('category_products', category='books') }}" hx-target="#products-container">
                <div class="category-icon">
                    <i class="fas fa-book"></i>
                </div>
                <h3>كتب</h3>
            </div>
        </div>
    </div>
</section>

<!-- Products Section -->
<section class="products-section" id="products">
    <div class="container">
        <div class="section-header">
            <h2 class="section-title" id="products-title">المنتجات المميزة</h2>
            <div class="filter-options">
                <select class="form-select" hx-get="{{ url_for('filter_products') }}" hx-target="#products-container" hx-trigger="change" name="sort">
                    <option value="default">الترتيب حسب</option>
                    <option value="bestseller">الأكثر مبيعاً</option>
                    <option value="newest">الأحدث</option>
                    <option value="price-low">السعر: من الأقل للأعلى</option>
                    <option value="price-high">السعر: من الأعلى للأقل</option>
                </select>
            </div>
        </div>
        
        <div id="products-container">
            {% include 'partials/products.html' %}
        </div>
    </div>
</section>

<!-- Newsletter Section -->
<section class="newsletter-section">
    <div class="container">
        <div class="newsletter-content">
            <div class="newsletter-info">
                <h3>اشترك في نشرتنا البريدية</h3>
                <p>احصل على أحدث العروض والخصومات مباشرة في بريدك الإلكتروني</p>
            </div>
            <form class="newsletter-form" hx-post="{{ url_for('newsletter_subscribe') }}" hx-target="#newsletter-message">
                <input type="email" name="email" placeholder="بريدك الإلكتروني" required>
                <button type="submit" class="btn btn-primary">
                    اشترك الآن
                    <span class="htmx-indicator">
                        <span class="loading-spinner"></span>
                    </span>
                </button>
            </form>
            <div id="newsletter-message"></div>
        </div>
    </div>
</section>
{% endblock %}''',

    'ecommerce/templates/product.html': '''{% extends "base.html" %}

{% block title %}{{ product.name }} - متجرنا{% endblock %}

{% block content %}
<div class="product-detail-section">
    <div class="container">
        <nav aria-label="breadcrumb">
            <ol class="breadcrumb">
                <li class="breadcrumb-item"><a href="{{ url_for('index') }}">الرئيسية</a></li>
                <li class="breadcrumb-item"><a href="#">{{ product.category }}</a></li>
                <li class="breadcrumb-item active">{{ product.name }}</li>
            </ol>
        </nav>

        <div class="product-detail-container">
            <div class="product-images">
                <div class="main-image">
                    <img src="{{ product.image_url or 'https://via.placeholder.com/600x600' }}" 
                         alt="{{ product.name }}" id="mainProductImage">
                </div>
                <div class="thumbnail-images">
                    <img src="{{ product.image_url or 'https://via.placeholder.com/100x100' }}" 
                         alt="{{ product.name }}" class="thumbnail active">
                    <img src="https://via.placeholder.com/100x100" alt="{{ product.name }}" class="thumbnail">
                    <img src="https://via.placeholder.com/100x100" alt="{{ product.name }}" class="thumbnail">
                    <img src="https://via.placeholder.com/100x100" alt="{{ product.name }}" class="thumbnail">
                </div>
            </div>

            <div class="product-info">
                <h1>{{ product.name }}</h1>
                
                <div class="product-meta">
                    <div class="product-rating">
                        <i class="fas fa-star"></i>
                        <i class="fas fa-star"></i>
                        <i class="fas fa-star"></i>
                        <i class="fas fa-star"></i>
                        <i class="far fa-star"></i>
                        <span>(24 تقييم)</span>
                    </div>
                    <div class="product-category">
                        <i class="fas fa-tag"></i> {{ product.category }}
                    </div>
                </div>

                <div class="product-price">
                    {{ "%.2f"|format(product.price) }} 
                    <span class="currency">ريال</span>
                    {% if product.old_price %}
                        <span class="old-price">{{ "%.2f"|format(product.old_price) }} ريال</span>
                        <span class="discount">وفر {{ "%.2f"|format(product.old_price - product.price) }} ريال</span>
                    {% endif %}
                </div>

                <div class="product-description">
                    <h3>وصف المنتج</h3>
                    <p>{{ product.description }}</p>
                </div>

                <div class="product-actions">
                    <div class="quantity-selector">
                        <label>الكمية:</label>
                        <div class="quantity-controls">
                            <button type="button" id="decreaseQty">-</button>
                            <input type="number" id="quantity" value="1" min="1" max="10">
                            <button type="button" id="increaseQty">+</button>
                        </div>
                    </div>

                    {% if current_user and current_user.is_authenticated %}
                        <form method="POST" action="{{ url_for('add_to_cart') }}" id="addToCartForm">
                            <input type="hidden" name="product_id" value="{{ product._id }}">
                            <input type="hidden" name="quantity" id="cartQuantity" value="1">
                            <button type="submit" class="btn btn-lg btn-primary">
                                <i class="fas fa-shopping-cart"></i>
                                أضف إلى السلة
                            </button>
                        </form>
                    {% else %}
                        <a href="{{ url_for('login') }}" class="btn btn-lg btn-primary">
                            <i class="fas fa-sign-in-alt"></i>
                            سجل دخولك للشراء
                        </a>
                    {% endif %}

                    <button class="btn btn-lg btn-outline">
                        <i class="far fa-heart"></i>
                        أضف للمفضلة
                    </button>
                </div>

                <div class="product-features">
                    <h3>مميزات المنتج</h3>
                    <ul>
                        <li><i class="fas fa-check-circle"></i> شحن مجاني للطلبات فوق 200 ريال</li>
                        <li><i class="fas fa-check-circle"></i> إرجاع مجاني خلال 14 يوم</li>
                        <li><i class="fas fa-check-circle"></i> ضمان الجودة الأصلية</li>
                        <li><i class="fas fa-check-circle"></i> دعم فني على مدار الساعة</li>
                    </ul>
                </div>
            </div>
        </div>

        <div class="product-tabs">
            <div class="tabs-header">
                <button class="tab-btn active" data-tab="description">الوصف</button>
                <button class="tab-btn" data-tab="specs">المواصفات</button>
                <button class="tab-btn" data-tab="reviews">التقييمات</button>
            </div>
            
            <div class="tabs-content">
                <div class="tab-pane active" id="description">
                    <h3>وصف المنتج</h3>
                    <p>{{ product.description }}</p>
                    <p>هذا المنتج مصنوع من أجود المواد ويلبي جميع معايير الجودة العالمية. يتميز بتصميم عصري وألوان جذابة تناسب جميع الأذواق.</p>
                </div>
                
                <div class="tab-pane" id="specs">
                    <h3>المواصفات الفنية</h3>
                    <table class="specs-table">
                        <tr>
                            <td>النوع</td>
                            <td>{{ product.category }}</td>
                        </tr>
                        <tr>
                            <td>الماركة</td>
                            <td>ماركة عالمية</td>
                        </tr>
                        <tr>
                            <td>الضمان</td>
                            <td>سنتان</td>
                        </tr>
                        <tr>
                            <td>بلد المنشأ</td>
                            <td>الصين</td>
                        </tr>
                    </table>
                </div>
                
                <div class="tab-pane" id="reviews">
                    <h3>تقييمات العملاء</h3>
                    <div class="reviews-summary">
                        <div class="average-rating">
                            <div class="rating-number">4.5</div>
                            <div class="rating-stars">
                                <i class="fas fa-star"></i>
                                <i class="fas fa-star"></i>
                                <i class="fas fa-star"></i>
                                <i class="fas fa-star"></i>
                                <i class="far fa-star"></i>
                            </div>
                            <div class="rating-count">24 تقييم</div>
                        </div>
                        <div class="rating-bars">
                            <div class="rating-bar">
                                <span>5 نجوم</span>
                                <div class="bar">
                                    <div class="fill" style="width: 70%"></div>
                                </div>
                                <span>70%</span>
                            </div>
                            <div class="rating-bar">
                                <span>4 نجوم</span>
                                <div class="bar">
                                    <div class="fill" style="width: 20%"></div>
                                </div>
                                <span>20%</span>
                            </div>
                            <div class="rating-bar">
                                <span>3 نجوم</span>
                                <div class="bar">
                                    <div class="fill" style="width: 5%"></div>
                                </div>
                                <span>5%</span>
                            </div>
                            <div class="rating-bar">
                                <span>نجمتان</span>
                                <div class="bar">
                                    <div class="fill" style="width: 3%"></div>
                                </div>
                                <span>3%</span>
                            </div>
                            <div class="rating-bar">
                                <span>نجمة</span>
                                <div class="bar">
                                    <div class="fill" style="width: 2%"></div>
                                </div>
                                <span>2%</span>
                            </div>
                        </div>
                    </div>
                    
                    <div class="reviews-list">
                        <div class="review-item">
                            <div class="review-header">
                                <div class="reviewer-info">
                                    <div class="reviewer-name">أحمد محمد</div>
                                    <div class="review-date">15 أكتوبر 2023</div>
                                </div>
                                <div class="review-rating">
                                    <i class="fas fa-star"></i>
                                    <i class="fas fa-star"></i>
                                    <i class="fas fa-star"></i>
                                    <i class="fas fa-star"></i>
                                    <i class="fas fa-star"></i>
                                </div>
                            </div>
                            <div class="review-content">
                                منتج رائع جداً وجودته ممتازة، أنصح به بشدة
                            </div>
                        </div>
                        
                        <div class="review-item">
                            <div class="review-header">
                                <div class="reviewer-info">
                                    <div class="reviewer-name">فاطمة علي</div>
                                    <div class="review-date">10 أكتوبر 2023</div>
                                </div>
                                <div class="review-rating">
                                    <i class="fas fa-star"></i>
                                    <i class="fas fa-star"></i>
                                    <i class="fas fa-star"></i>
                                    <i class="fas fa-star"></i>
                                    <i class="far fa-star"></i>
                                </div>
                            </div>
                            <div class="review-content">
                                جيد ولكن يمكن تحسين التغليف
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="related-products">
            <h2>منتجات مشابهة</h2>
            <div class="products-grid">
                {% for product in related_products %}
                    <div class="product-card">
                        <img src="{{ product.image_url or 'https://via.placeholder.com/280x220' }}" 
                             alt="{{ product.name }}" class="product-image">
                        <div class="product-info">
                            <h3 class="product-name">{{ product.name }}</h3>
                            <p class="product-price">{{ "%.2f"|format(product.price) }} ريال</p>
                            <a href="{{ url_for('product_detail', product_id=product._id) }}" class="btn btn-outline">عرض التفاصيل</a>
                        </div>
                    </div>
                {% endfor %}
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    'ecommerce/templates/cart.html': '''{% extends "base.html" %}

{% block title %}سلة التسوق - متجرنا{% endblock %}

{% block content %}
<div class="cart-section">
    <div class="container">
        <h1>سلة التسوق</h1>
        
        {% if cart_items %}
            <table class="cart-table">
                <thead>
                    <tr>
                        <th>المنتج</th>
                        <th>السعر</th>
                        <th>الكمية</th>
                        <th>المجموع</th>
                        <th>الإجراءات</th>
                    </tr>
                </thead>
                <tbody>
                    {% for item in cart_items %}
                        <tr>
                            <td>
                                <div style="display: flex; align-items: center; gap: 1rem;">
                                    <img src="{{ item.product.image_url or 'https://via.placeholder.com/80x80' }}" 
                                         alt="{{ item.product.name }}" style="width: 80px; height: 80px; object-fit: cover; border-radius: 8px;">
                                    <div>
                                        <h4>{{ item.product.name }}</h4>
                                        <p style="color: var(--gray-color); font-size: 0.9rem;">{{ item.product.category }}</p>
                                    </div>
                                </div>
                            </td>
                            <td>{{ "%.2f"|format(item.product.price) }} ريال</td>
                            <td>
                                <form method="POST" action="{{ url_for('update_cart') }}" style="display: flex; align-items: center; gap: 0.5rem;">
                                    <input type="hidden" name="product_id" value="{{ item.product._id }}">
                                    <input type="number" name="quantity" value="{{ item.quantity }}" min="1" max="10" 
                                           style="width: 60px; padding: 0.5rem; border: 1px solid #ddd; border-radius: 4px;">
                                    <button type="submit" class="btn btn-sm">تحديث</button>
                                </form>
                            </td>
                            <td>{{ "%.2f"|format(item.total) }} ريال</td>
                            <td>
                                <form method="POST" action="{{ url_for('remove_from_cart') }}">
                                    <input type="hidden" name="product_id" value="{{ item.product._id }}">
                                    <button type="submit" class="btn btn-sm btn-danger">
                                        <i class="fas fa-trash"></i>
                                    </button>
                                </form>
                            </td>
                        </tr>
                    {% endfor %}
                </tbody>
            </table>
            
            <div class="cart-total">
                الإجمالي: {{ "%.2f"|format(total) }} ريال
            </div>
            
            <div style="text-align: left; margin-top: 2rem;">
                <form method="POST" action="{{ url_for('checkout') }}">
                    <button type="submit" class="btn btn-lg btn-success">
                        <i class="fas fa-credit-card"></i>
                        إتمام الشراء
                    </button>
                </form>
            </div>
        {% else %}
            <div class="no-products">
                <i class="fas fa-shopping-cart"></i>
                <h3>سلة التسوق فارغة</h3>
                <p>لم تقم بإضافة أي منتجات إلى سلة التسوق بعد</p>
                <a href="{{ url_for('index') }}" class="btn btn-primary">تسوق الآن</a>
            </div>
        {% endif %}
    </div>
</div>
{% endblock %}''',

    'ecommerce/templates/orders.html': '''{% extends "base.html" %}

{% block title %}طلباتي - متجرنا{% endblock %}

{% block content %}
<div class="orders-section">
    <div class="container">
        <h1>طلباتي</h1>
        
        {% if orders %}
            <div class="orders-list">
                {% for order in orders %}
                    <div class="order-card">
                        <div class="order-header">
                            <div>
                                <h3>طلب #{{ order._id }}</h3>
                                <p class="order-date">{{ order._id.generation_time.strftime('%Y-%m-%d %H:%M') }}</p>
                            </div>
                            <div class="order-status">
                                <span class="status-badge status-{{ order.status }}">{{ order.status }}</span>
                            </div>
                        </div>
                        
                        <div class="order-items">
                            {% for item in order.items %}
                                {% set product = product_model.get_by_id(item.product_id) %}
                                {% if product %}
                                    <div class="order-item">
                                        <img src="{{ product.image_url or 'https://via.placeholder.com/60x60' }}" 
                                             alt="{{ product.name }}" class="order-item-image">
                                        <div class="order-item-info">
                                            <h4>{{ product.name }}</h4>
                                            <p>الكمية: {{ item.quantity }}</p>
                                        </div>
                                        <div class="order-item-price">
                                            {{ "%.2f"|format(product.price * item.quantity) }} ريال
                                        </div>
                                    </div>
                                {% endif %}
                            {% endfor %}
                        </div>
                        
                        <div class="order-footer">
                            <div class="order-total">
                                المجموع: {{ "%.2f"|format(order.total) }} ريال
                            </div>
                        </div>
                    </div>
                {% endfor %}
            </div>
        {% else %}
            <div class="no-products">
                <i class="fas fa-receipt"></i>
                <h3>لا توجد طلبات</h3>
                <p>لم تقم بإنشاء أي طلبات بعد</p>
                <a href="{{ url_for('index') }}" class="btn btn-primary">تسوق الآن</a>
            </div>
        {% endif %}
    </div>
</div>
{% endblock %}''',

    'ecommerce/templates/login.html': '''{% extends "base.html" %}

{% block title %}تسجيل الدخول - متجرنا{% endblock %}

{% block content %}
<div class="auth-section">
    <div class="container">
        <div class="form-container">
            <h1>تسجيل الدخول</h1>
            
            <form method="POST">
                <div class="form-group">
                    <label for="email">البريد الإلكتروني:</label>
                    <input type="email" name="email" id="email" class="form-control" required>
                </div>
                
                <div class="form-group">
                    <label for="password">كلمة المرور:</label>
                    <input type="password" name="password" id="password" class="form-control" required>
                </div>
                
                <button type="submit" class="btn btn-primary" style="width: 100%;">تسجيل الدخول</button>
            </form>
            
            <div style="text-align: center; margin-top: 1.5rem;">
                <p>ليس لديك حساب؟ <a href="{{ url_for('register') }}" class="btn-link">إنشاء حساب جديد</a></p>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    'ecommerce/templates/register.html': '''{% extends "base.html" %}

{% block title %}إنشاء حساب - متجرنا{% endblock %}

{% block content %}
<div class="auth-section">
    <div class="container">
        <div class="form-container">
            <h1>إنشاء حساب جديد</h1>
            
            <form method="POST">
                <div class="form-group">
                    <label for="name">الاسم:</label>
                    <input type="text" name="name" id="name" class="form-control" required>
                </div>
                
                <div class="form-group">
                    <label for="email">البريد الإلكتروني:</label>
                    <input type="email" name="email" id="email" class="form-control" required>
                </div>
                
                <div class="form-group">
                    <label for="password">كلمة المرور:</label>
                    <input type="password" name="password" id="password" class="form-control" required>
                </div>
                
                <button type="submit" class="btn btn-primary" style="width: 100%;">إنشاء الحساب</button>
            </form>
            
            <div style="text-align: center; margin-top: 1.5rem;">
                <p>لديك حساب بالفعل؟ <a href="{{ url_for('login') }}" class="btn-link">تسجيل الدخول</a></p>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    'ecommerce/templates/admin.html': '''{% extends "base.html" %}

{% block title %}لوحة التحكم - متجرنا{% endblock %}

{% block content %}
<div class="admin-section">
    <div class="container">
        <h1>لوحة التحكم</h1>
        
        <!-- Add Product Form -->
        <div class="admin-card">
            <h2>إضافة منتج جديد</h2>
            <form method="POST" action="{{ url_for('add_product') }}">
                <div class="form-row">
                    <div class="form-group">
                        <label for="name">اسم المنتج:</label>
                        <input type="text" name="name" id="name" class="form-control" required>
                    </div>
                    
                    <div class="form-group">
                        <label for="category">الفئة:</label>
                        <input type="text" name="category" id="category" class="form-control" required>
                    </div>
                </div>
                
                <div class="form-group">
                    <label for="description">الوصف:</label>
                    <textarea name="description" id="description" class="form-control" rows="3" required></textarea>
                </div>
                
                <div class="form-row">
                    <div class="form-group">
                        <label for="price">السعر:</label>
                        <input type="number" name="price" id="price" step="0.01" class="form-control" required>
                    </div>
                    
                    <div class="form-group">
                        <label for="image_url">رابط الصورة:</label>
                        <input type="url" name="image_url" id="image_url" class="form-control">
                    </div>
                </div>
                
                <button type="submit" class="btn btn-success">إضافة المنتج</button>
            </form>
        </div>
        
        <!-- Products List -->
        <div class="admin-card">
            <h2>المنتجات الحالية</h2>
            <div class="products-grid">
                {% for product in products %}
                    <div class="product-card">
                        <img src="{{ product.image_url or 'https://via.placeholder.com/280x220' }}" 
                             alt="{{ product.name }}" class="product-image">
                        <div class="product-info">
                            <h3 class="product-name">{{ product.name }}</h3>
                            <p class="product-price">{{ "%.2f"|format(product.price) }} ريال</p>
                            <p class="product-category">{{ product.category }}</p>
                        </div>
                    </div>
                {% endfor %}
            </div>
        </div>
        
        <!-- Orders List -->
        <div class="admin-card">
            <h2>الطلبات</h2>
            <div class="orders-table">
                <table class="cart-table">
                    <thead>
                        <tr>
                            <th>رقم الطلب</th>
                            <th>المستخدم</th>
                            <th>الحالة</th>
                            <th>المجموع</th>
                            <th>الإجراءات</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for order in orders %}
                            <tr>
                                <td>{{ order._id }}</td>
                                <td>{{ order.user_id }}</td>
                                <td>
                                    <form method="POST" action="{{ url_for('update_order_status') }}" style="display: inline;">
                                        <input type="hidden" name="order_id" value="{{ order._id }}">
                                        <select name="status" class="form-select" style="width: auto; display: inline-block;">
                                            <option value="pending" {% if order.status == 'pending' %}selected{% endif %}>قيد الانتظار</option>
                                            <option value="processing" {% if order.status == 'processing' %}selected{% endif %}>قيد المعالجة</option>
                                            <option value="shipped" {% if order.status == 'shipped' %}selected{% endif %}>تم الشحن</option>
                                            <option value="delivered" {% if order.status == 'delivered' %}selected{% endif %}>تم التوصيل</option>
                                        </select>
                                        <button type="submit" class="btn btn-sm btn-primary">تحديث</button>
                                    </form>
                                </td>
                                <td>{{ "%.2f"|format(order.total) }} ريال</td>
                                <td>
                                    <a href="#" class="btn btn-sm btn-outline">عرض التفاصيل</a>
                                </td>
                            </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',

    'ecommerce/templates/partials/products.html': '''{% if products %}
    <div class="products-grid">
        {% for product in products %}
            <div class="product-card">
                {% if product.price < 50 %}
                    <span class="product-badge">عروض خاصة</span>
                {% endif %}
                
                <div class="product-image-container">
                    <img src="{{ product.image_url or 'https://via.placeholder.com/280x220' }}" 
                         alt="{{ product.name }}" class="product-image">
                    <div class="product-actions">
                        <button class="action-btn quick-view" 
                                hx-get="{{ url_for('product_quick_view', product_id=product._id) }}" 
                                hx-target="#product-modal"
                                title="عرض سريع">
                            <i class="fas fa-eye"></i>
                        </button>
                        <button class="action-btn add-to-wishlist" title="المفضلة">
                            <i class="far fa-heart"></i>
                        </button>
                    </div>
                </div>
                
                <div class="product-info">
                    <div class="product-category">{{ product.category }}</div>
                    <h3 class="product-name">
                        <a href="{{ url_for('product_detail', product_id=product._id) }}">
                            {{ product.name }}
                        </a>
                    </h3>
                    
                    <div class="product-rating">
                        <i class="fas fa-star"></i>
                        <i class="fas fa-star"></i>
                        <i class="fas fa-star"></i>
                        <i class="fas fa-star"></i>
                        <i class="far fa-star"></i>
                        <span>(24)</span>
                    </div>
                    
                    <div class="product-price">
                        {{ "%.2f"|format(product.price) }} 
                        <span class="currency">ريال</span>
                        {% if product.old_price %}
                            <span class="old-price">{{ "%.2f"|format(product.old_price) }} ريال</span>
                        {% endif %}
                    </div>
                    
                    <div class="product-buttons">
                        <a href="{{ url_for('product_detail', product_id=product._id) }}" 
                           class="btn btn-outline">التفاصيل</a>
                        
                        {% if current_user and current_user.is_authenticated %}
                            <form method="POST" action="{{ url_for('add_to_cart') }}" class="add-to-cart-form">
                                <input type="hidden" name="product_id" value="{{ product._id }}">
                                <input type="hidden" name="quantity" value="1">
                                <button type="submit" class="btn btn-primary">
                                    <i class="fas fa-shopping-cart"></i>
                                    أضف للسلة
                                </button>
                            </form>
                        {% else %}
                            <a href="{{ url_for('login') }}" class="btn btn-primary">
                                <i class="fas fa-shopping-cart"></i>
                                أضف للسلة
                            </a>
                        {% endif %}
                    </div>
                </div>
            </div>
        {% endfor %}
    </div>
    
    {% if not query and products|length >= 12 %}
        <div class="pagination">
            {% if page > 1 %}
                <a href="{{ url_for('index', page=page-1) }}" class="page-link">
                    <i class="fas fa-chevron-right"></i>
                </a>
            {% endif %}
            
            {% for p in range(1, 4) %}
                <a href="{{ url_for('index', page=p) }}" 
                   class="page-link {% if page == p %}active{% endif %}">
                    {{ p }}
                </a>
            {% endfor %}
            
            <a href="{{ url_for('index', page=page+1) }}" class="page-link">
                <i class="fas fa-chevron-left"></i>
            </a>
        </div>
    {% endif %}
{% else %}
    <div class="no-products">
        <i class="fas fa-box-open"></i>
        <h3>لا توجد منتجات</h3>
        <p>لم يتم العثور على منتجات تطابق بحثك</p>
        <a href="{{ url_for('index') }}" class="btn btn-primary">تصفح جميع المنتجات</a>
    </div>
{% endif %}''',

    'ecommerce/templates/partials/product_quick_view.html': '''<div class="modal-content">
    <button class="modal-close" onclick="this.closest('.modal').classList.remove('show')">
        <i class="fas fa-times"></i>
    </button>
    
    <div style="display: flex; gap: 2rem; flex-wrap: wrap;">
        <div style="flex: 1; min-width: 300px;">
            <img src="{{ product.image_url or 'https://via.placeholder.com/400x400' }}" 
                 alt="{{ product.name }}" style="width: 100%; border-radius: 10px;">
        </div>
        <div style="flex: 1; min-width: 300px;">
            <h2>{{ product.name }}</h2>
            <div class="product-rating">
                <i class="fas fa-star"></i>
                <i class="fas fa-star"></i>
                <i class="fas fa-star"></i>
                <i class="fas fa-star"></i>
                <i class="far fa-star"></i>
                <span>(24 تقييم)</span>
            </div>
            <p class="product-price" style="font-size: 2rem; margin: 1rem 0;">
                {{ "%.2f"|format(product.price) }} ريال
            </p>
            <p style="margin-bottom: 2rem;">{{ product.description }}</p>
            
            {% if current_user and current_user.is_authenticated %}
                <form method="POST" action="{{ url_for('add_to_cart') }}">
                    <input type="hidden" name="product_id" value="{{ product._id }}">
                    <div class="form-group">
                        <label for="quantity">الكمية:</label>
                        <input type="number" name="quantity" id="quantity" value="1" min="1" max="10" class="form-control">
                    </div>
                    <button type="submit" class="btn btn-success" style="width: 100%;">
                        <i class="fas fa-shopping-cart"></i>
                        أضف إلى السلة
                    </button>
                </form>
            {% else %}
                <p>يرجى <a href="{{ url_for('login') }}">تسجيل الدخول</a> لإضافة المنتج إلى السلة</p>
            {% endif %}
        </div>
    </div>
</div>

<script>
    document.querySelector('.modal').classList.add('show');
</script>''',

    'ecommerce/templates/partials/alerts.html': '''{% with messages = get_flashed_messages(with_categories=true) %}
    {% if messages %}
        {% for category, message in messages %}
            <div class="alert alert-{{ category }}">
                <i class="fas fa-{% if category == 'success' %}check-circle{% elif category == 'error' %}exclamation-circle{% else %}info-circle{% endif %}"></i>
                {{ message }}
            </div>
        {% endfor %}
    {% endif %}
{% endwith %}''',

    'ecommerce/templates/partials/header.html': '''<header>
    <nav>
        <a href="{{ url_for('index') }}" class="logo">
            <img src="{{ url_for('static', filename='img/logo.png') }}" alt="متجرنا">
            متجرنا
        </a>
        
        <div class="search-container">
            <form class="search-form" hx-get="{{ url_for('search') }}" hx-target="#products-container" hx-trigger="keyup changed delay:500ms">
                <input type="text" name="q" class="search-input" placeholder="ابحث عن منتج...">
                <button type="submit" class="search-btn">
                    <i class="fas fa-search"></i>
                </button>
            </form>
        </div>
        
        <ul class="nav-links">
            <li><a href="{{ url_for('index') }}">الرئيسية</a></li>
            {% if current_user and current_user.is_authenticated %}
                <li>
                    <a href="{{ url_for('cart') }}" hx-get="{{ url_for('cart') }}" hx-target="#cart-modal" hx-trigger="click">
                        <i class="fas fa-shopping-cart"></i>
                        السلة
                        {% if session.cart and session.cart|length > 0 %}
                            <span class="cart-count">{{ session.cart|length }}</span>
                        {% endif %}
                    </a>
                </li>
                {% if current_user.is_admin %}
                    <li><a href="{{ url_for('admin') }}">لوحة التحكم</a></li>
                {% endif %}
                <li><a href="{{ url_for('logout') }}">تسجيل الخروج</a></li>
            {% else %}
                <li><a href="{{ url_for('login') }}" hx-get="{{ url_for('login') }}" hx-target="#auth-modal" hx-trigger="click">تسجيل الدخول</a></li>
                <li><a href="{{ url_for('register') }}" hx-get="{{ url_for('register') }}" hx-target="#auth-modal" hx-trigger="click">إنشاء حساب</a></li>
            {% endif %}
        </ul>
    </nav>
</header>''',

    'ecommerce/templates/partials/footer.html': '''<footer>
    <div class="footer-content">
        <div class="footer-links">
            <a href="#">من نحن</a>
            <a href="#">اتصل بنا</a>
            <a href="#">الشروط والأحكام</a>
            <a href="#">سياسة الخصوصية</a>
        </div>
        <p>&copy; 2023 متجر إلكتروني. جميع الحقوق محفوظة</p>
    </div>
</footer>'''
}

# دالة لإنشاء الملفات
def create_files():
    for file_path, content in files_content.items():
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"تم إنشاء الملف: {file_path}")
        except Exception as e:
            print(f"خطأ في إنشاء الملف {file_path}: {e}")

# دالة لإنشاء ملف ZIP
def create_zip():
    with zipfile.ZipFile('ecommerce_project.zip', 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk('ecommerce'):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, 'ecommerce')
                zipf.write(file_path, arcname)
    print("تم إنشاء ملف ZIP: ecommerce_project.zip")

# دالة رئيسية
def main():
    print("جاري إنشاء هيكل المشروع...")
    create_directory_structure()
    
    print("\nجاري إنشاء الملفات...")
    create_files()
    
    print("\nجاري إنشاء ملف ZIP...")
    create_zip()
    
    print("\n✅ تم إنشاء المشروع بنجاح!")
    print("\nللتشغيل:")
    print("1. cd ecommerce")
    print("2. pip install -r requirements.txt")
    print("3. python app.py")
    print("\nأو قم بتحميل ملف ecommerce_project.zip")

if __name__ == "__main__":
    main()
