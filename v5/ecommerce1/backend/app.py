"""
Project: E-commerce Professional Backend
Author: AI Expert with 20+ years of professional experience
Date: 2023
Description: Flask application for a professional e-commerce platform with
             advanced features, security, and performance optimizations.
"""

from flask import Flask, render_template, request, redirect, url_for, session, \
    flash, jsonify, make_response, abort, current_app
from flask_login import LoginManager, UserMixin, login_user, login_required, \
    logout_user, current_user, login_fresh
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_cors import CORS
from flask_talisman import Talisman
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.exceptions import BadRequest, NotFound, Forbidden, Unauthorized
from bson.objectid import ObjectId
from bson.errors import InvalidId
from datetime import datetime, timedelta
import os
import logging
from functools import wraps
from config import Config
from models import Product, User, Order

# Initialize Flask app with security headers
app = Flask(__name__)
app.config.from_object(Config)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("flask_app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize extensions
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'يرجى تسجيل الدخول للوصول إلى هذه الصفحة'
login_manager.login_message_category = 'error'

# Rate limiting to prevent brute force attacks
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

# Security headers
csp = {
    'default-src': "'self'",
    'script-src': [
        "'self'",
        "'unsafe-inline'",
        "https://unpkg.com",
        "https://cdnjs.cloudflare.com"
    ],
    'style-src': [
        "'self'",
        "'unsafe-inline'",
        "https://fonts.googleapis.com",
        "https://cdnjs.cloudflare.com"
    ],
    'img-src': [
        "'self'",
        "data:",
        "https://via.placeholder.com",
        "https://images.unsplash.com"
    ],
    'font-src': [
        "'self'",
        "https://fonts.gstatic.com",
        "https://cdnjs.cloudflare.com"
    ],
    'connect-src': "'self'",
    'frame-src': "'none'"
}
Talisman(app, content_security_policy=csp, force_https=False)

# Initialize CORS for potential API usage
CORS(app)

# Initialize models
product_model = Product()
user_model = User()
order_model = Order()

class User(UserMixin):
    """Custom User class for Flask-Login integration"""
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.email = user_data['email']
        self.name = user_data['name']
        self.is_admin = user_data.get('is_admin', False)
        self.created_at = user_data.get('created_at', datetime.utcnow())
        self.last_login = user_data.get('last_login', None)
    
    @property
    def is_active(self):
        """Required by Flask-Login to check if user is active"""
        return True

@login_manager.user_loader
def load_user(user_id):
    """Load user for Flask-Login"""
    try:
        # Validate ObjectId format
        if not ObjectId.is_valid(user_id):
            return None
            
        user_data = user_model.get_by_id(user_id)
        if user_data:
            # Update last login time
            user_model.update(user_id, {'last_login': datetime.utcnow()})
            return User(user_data)
        return None
    except Exception as e:
        logger.error(f"Error loading user {user_id}: {str(e)}")
        return None

# Context processor to make current_user available in all templates
@app.context_processor
def inject_user():
    """Inject current_user into all templates"""
    return dict(current_user=current_user)

# Custom decorators
def admin_required(func):
    """Decorator to check if user is admin"""
    @wraps(func)
    def decorated_view(*args, **kwargs):
        if not current_user.is_authenticated:
            return login_manager.unauthorized()
        if not current_user.is_admin:
            flash('غير مصرح لك بالوصول', 'error')
            return redirect(url_for('index'))
        return func(*args, **kwargs)
    return decorated_view

def api_key_required(func):
    """Decorator to check for API key in requests"""
    @wraps(func)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-KEY')
        if not api_key or api_key != current_app.config['API_KEY']:
            return jsonify({'error': 'Unauthorized access'}), 401
        return func(*args, **kwargs)
    return decorated_function

def validate_product_id(f):
    """Decorator to validate product ID format"""
    @wraps(f)
    def decorated_function(product_id, *args, **kwargs):
        if not ObjectId.is_valid(product_id):
            flash('معرف المنتج غير صالح', 'error')
            return redirect(url_for('index'))
        return f(product_id, *args, **kwargs)
    return decorated_function

# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    """Custom 404 error handler"""
    logger.warning(f"Page not found: {request.path}")
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'error': 'Page not found'}), 404
    return render_template('404.html'), 404

@app.errorhandler(403)
def forbidden(e):
    """Custom 403 error handler"""
    logger.warning(f"Access forbidden: {request.path}")
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'error': 'Forbidden'}), 403
    flash('غير مصرح لك بالوصول إلى هذه الصفحة', 'error')
    return redirect(url_for('index'))

@app.errorhandler(500)
def internal_server_error(e):
    """Custom 500 error handler"""
    logger.error(f"Server error: {str(e)}", exc_info=True)
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'error': 'Internal server error'}), 500
    return render_template('500.html'), 500

# Routes
@app.route('/')
def index():
    """Home page with pagination"""
    page = request.args.get('page', 1, type=int)
    per_page = 12
    skip = (page - 1) * per_page
    
    # Get featured products
    featured_products = product_model.get_featured_products(limit=8)
    
    # Get all products with pagination
    products = product_model.get_all(limit=per_page, skip=skip)
    
    # Get top categories for statistics
    top_categories = product_model.get_top_categories(limit=5)
    
    # Check if we're on the last page
    is_last_page = len(products) < per_page
    
    return render_template(
        'index.html', 
        products=products, 
        page=page,
        featured_products=featured_products,
        top_categories=top_categories,
        is_last_page=is_last_page
    )

@app.route('/search')
def search():
    """Advanced search with filters"""
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    sort_by = request.args.get('sort', 'relevance')
    
    # Advanced search with filters
    products = product_model.advanced_search(
        query=query,
        category=category,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by
    )
    
    # Log search for analytics
    if query:
        logger.info(f"Search performed: '{query}' - {len(products)} results")
    
    # Return partial template for HTMX requests
    if request.headers.get('HX-Request'):
        return render_template('partials/products.html', products=products, query=query)
    
    # Return full page for regular requests
    return render_template(
        'search.html', 
        products=products, 
        query=query,
        category=category,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by
    )

@app.route('/category/<category>')
def category_products(category):
    """Products by category with subcategories"""
    # Get main category products
    products = product_model.get_by_category(category)
    
    # Get subcategories for this category
    subcategories = product_model.get_subcategories(category)
    
    # Return partial template for HTMX requests
    if request.headers.get('HX-Request'):
        return render_template('partials/products.html', products=products)
    
    # Return full page for regular requests
    return render_template(
        'category.html', 
        products=products, 
        category=category,
        subcategories=subcategories
    )

@app.route('/filter')
def filter_products():
    """Filter and sort products"""
    sort_by = request.args.get('sort', 'default')
    category = request.args.get('category', '')
    
    # Get products based on category or all
    if category:
        products = product_model.get_by_category(category)
    else:
        products = product_model.get_all()
    
    # Sort products
    if sort_by == 'price-low':
        products = sorted(products, key=lambda x: x['price'])
    elif sort_by == 'price-high':
        products = sorted(products, key=lambda x: x['price'], reverse=True)
    elif sort_by == 'newest':
        products = sorted(products, key=lambda x: x.get('_id', x.get('created_at', datetime.min)), reverse=True)
    elif sort_by == 'bestseller':
        products = sorted(products, key=lambda x: x.get('sales_count', 0), reverse=True)
    elif sort_by == 'rating':
        products = sorted(products, key=lambda x: x.get('average_rating', 0), reverse=True)
    
    # Return partial template for HTMX requests
    if request.headers.get('HX-Request'):
        return render_template('partials/products.html', products=products)
    
    # Return full page for regular requests
    return render_template(
        'filtered_products.html', 
        products=products,
        sort_by=sort_by,
        category=category
    )

@app.route('/product/<product_id>')
@validate_product_id
def product_detail(product_id):
    """Product detail page with recommendations"""
    product = product_model.get_by_id(product_id)
    if not product:
        flash('المنتج غير موجود', 'error')
        return redirect(url_for('index'))
    
    # Update product view count for analytics
    product_model.increment_view_count(product_id)
    
    # Get related products
    related_products = product_model.get_related_products(
        product_id, 
        product.get('category', '')
    )
    
    # Get product recommendations based on user's cart and history
    recommended_products = []
    if current_user.is_authenticated:
        recommended_products = product_model.get_personalized_recommendations(
            user_id=current_user.id,
            current_product_id=product_id
        )
    
    # Get product reviews
    reviews = product_model.get_reviews(product_id)
    
    # Calculate average rating
    avg_rating = product_model.calculate_average_rating(reviews) if reviews else 0
    
    return render_template(
        'product.html', 
        product=product, 
        related_products=related_products,
        recommended_products=recommended_products,
        reviews=reviews,
        avg_rating=avg_rating
    )

@app.route('/product/quick/<product_id>')
@validate_product_id
def product_quick_view(product_id):
    """Quick view modal for product"""
    product = product_model.get_by_id(product_id)
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    
    # Return modal content
    return render_template('partials/product_quick_view.html', product=product)

@app.route('/add_to_cart', methods=['POST'])
@login_required
@limiter.limit("10 per minute")
def add_to_cart():
    """Add product to cart with validation"""
    product_id = request.form.get('product_id')
    quantity = int(request.form.get('quantity', 1))
    
    # Validate product ID
    if not ObjectId.is_valid(product_id):
        flash('معرف المنتج غير صالح', 'error')
        return redirect(url_for('index'))
    
    # Validate product exists
    product = product_model.get_by_id(product_id)
    if not product:
        flash('المنتج غير موجود', 'error')
        return redirect(url_for('index'))
    
    # Validate quantity
    if quantity < 1 or quantity > 10:
        flash('الكمية غير صالحة', 'error')
        return redirect(url_for('product_detail', product_id=product_id))
    
    # Validate stock
    if product.get('stock', 0) < quantity:
        flash('الكمية المطلوبة غير متوفرة في المخزون', 'error')
        return redirect(url_for('product_detail', product_id=product_id))
    
    # Initialize cart if not exists
    if 'cart' not in session:
        session['cart'] = []
        session['cart_updated'] = datetime.utcnow().isoformat()
    
    # Check if product already in cart
    product_in_cart = False
    for item in session['cart']:
        if item['product_id'] == product_id:
            # Check if new quantity exceeds stock
            if item['quantity'] + quantity > product.get('stock', 0):
                flash('الكمية المطلوبة تتجاوز المخزون المتوفر', 'error')
                return redirect(url_for('product_detail', product_id=product_id))
                
            item['quantity'] += quantity
            product_in_cart = True
            break
    
    # Add new item to cart
    if not product_in_cart:
        session['cart'].append({
            'product_id': product_id,
            'quantity': quantity,
            'added_at': datetime.utcnow().isoformat()
        })
    
    # Mark session as modified
    session.modified = True
    session['cart_updated'] = datetime.utcnow().isoformat()
    
    # Log cart activity
    logger.info(f"User {current_user.id} added product {product_id} to cart")
    
    # Flash message
    flash('تمت إضافة المنتج إلى سلة التسوق', 'success')
    
    # Return appropriate response based on request type
    if request.headers.get('HX-Request'):
        # Return updated cart count for HTMX
        return render_template('partials/cart_count.html', cart_count=len(session['cart']))
    
    return redirect(url_for('index'))

@app.route('/cart')
@login_required
def cart():
    """Cart page with validation and recommendations"""
    cart_items = []
    total = 0
    out_of_stock_items = []
    
    if 'cart' in session and session['cart']:
        for item in session['cart']:
            product = product_model.get_by_id(item['product_id'])
            if product:
                # Check if product is in stock
                if product.get('stock', 0) < item['quantity']:
                    out_of_stock_items.append({
                        'product': product,
                        'requested_quantity': item['quantity'],
                        'available_quantity': product.get('stock', 0)
                    })
                    # Adjust quantity to available stock
                    if product.get('stock', 0) > 0:
                        item['quantity'] = product.get('stock', 0)
                    else:
                        # Remove out of stock item
                        session['cart'] = [i for i in session['cart'] if i['product_id'] != item['product_id']]
                        continue
                
                item_total = product['price'] * item['quantity']
                total += item_total
                cart_items.append({
                    'product': product,
                    'quantity': item['quantity'],
                    'total': item_total
                })
    
    # Get product recommendations based on cart
    recommended_products = []
    if cart_items:
        product_ids = [item['product']['_id'] for item in cart_items]
        recommended_products = product_model.get_cart_recommendations(product_ids)
    
    # Mark session as modified if we adjusted quantities
    if out_of_stock_items:
        session.modified = True
    
    # Return appropriate response based on request type
    if request.headers.get('HX-Request'):
        return render_template(
            'partials/cart_modal.html', 
            cart_items=cart_items, 
            total=total,
            out_of_stock_items=out_of_stock_items,
            recommended_products=recommended_products
        )
    
    return render_template(
        'cart.html', 
        cart_items=cart_items, 
        total=total,
        out_of_stock_items=out_of_stock_items,
        recommended_products=recommended_products
    )

@app.route('/update_cart', methods=['POST'])
@login_required
def update_cart():
    """Update cart item quantity"""
    product_id = request.form.get('product_id')
    quantity = int(request.form.get('quantity', 1))
    
    # Validate product ID
    if not ObjectId.is_valid(product_id):
        return jsonify({'error': 'Invalid product ID'}), 400
    
    # Validate quantity
    if quantity < 1 or quantity > 10:
        return jsonify({'error': 'Invalid quantity'}), 400
    
    # Validate product exists and stock
    product = product_model.get_by_id(product_id)
    if not product or product.get('stock', 0) < quantity:
        return jsonify({'error': 'Product not available in requested quantity'}), 400
    
    # Update cart
    if 'cart' in session:
        for item in session['cart']:
            if item['product_id'] == product_id:
                item['quantity'] = quantity
                session.modified = True
                session['cart_updated'] = datetime.utcnow().isoformat()
                break
    
    # Return updated cart for HTMX
    if request.headers.get('HX-Request'):
        cart_items = []
        total = 0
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
        
        # Render updated cart partial
        html = render_template(
            'partials/cart_items.html', 
            cart_items=cart_items, 
            total=total
        )
        return html
    
    return redirect(url_for('cart'))

@app.route('/remove_from_cart', methods=['POST'])
@login_required
def remove_from_cart():
    """Remove item from cart"""
    product_id = request.form.get('product_id')
    
    # Validate product ID
    if not ObjectId.is_valid(product_id):
        return jsonify({'error': 'Invalid product ID'}), 400
    
    if 'cart' in session:
        session['cart'] = [item for item in session['cart'] if item['product_id'] != product_id]
        session.modified = True
        session['cart_updated'] = datetime.utcnow().isoformat()
    
    # Return updated cart for HTMX
    if request.headers.get('HX-Request'):
        if 'cart' in session and session['cart']:
            cart_items = []
            total = 0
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
            
            # Render updated cart partial
            html = render_template(
                'partials/cart_items.html', 
                cart_items=cart_items, 
                total=total
            )
            return html
        else:
            # Return empty cart message
            return '<div class="no-products"><i class="fas fa-shopping-cart"></i><h3>سلة التسوق فارغة</h3></div>'
    
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['POST'])
@login_required
def checkout():
    """Process checkout with validation"""
    if 'cart' not in session or not session['cart']:
        flash('سلة التسوق فارغة', 'error')
        return redirect(url_for('cart'))
    
    # Validate all products in cart
    valid_cart = True
    for item in session['cart']:
        product = product_model.get_by_id(item['product_id'])
        if not product or product.get('stock', 0) < item['quantity']:
            valid_cart = False
            break
    
    if not valid_cart:
        flash('بعض المنتجات في السلة غير متوفرة بالكمية المطلوبة', 'error')
        return redirect(url_for('cart'))
    
    # Create order data
    order_data = {
        'user_id': ObjectId(current_user.id),
        'items': session['cart'],
        'status': 'pending',
        'total': 0,
        'created_at': datetime.utcnow(),
        'shipping_address': current_user.get('shipping_address', {}),
        'payment_method': 'cash_on_delivery'
    }
    
    # Calculate total
    for item in session['cart']:
        product = product_model.get_by_id(item['product_id'])
        if product:
            item_total = product['price'] * item['quantity']
            order_data['total'] += item_total
            
            # Deduct stock
            new_stock = max(0, product.get('stock', 0) - item['quantity'])
            product_model.update(item['product_id'], {'stock': new_stock})
    
    # Create order
    order_id = order_model.create(order_data)
    
    # Clear cart
    session['cart'] = []
    session.modified = True
    
    # Log order
    logger.info(f"Order created: {order_id} for user {current_user.id}")
    
    # Flash success message
    flash('تم إنشاء الطلب بنجاح', 'success')
    
    return redirect(url_for('order_confirmation', order_id=order_id))

@app.route('/order/<order_id>')
@login_required
def order_confirmation(order_id):
    """Order confirmation page"""
    # Validate order ID
    if not ObjectId.is_valid(order_id):
        flash('معرف الطلب غير صالح', 'error')
        return redirect(url_for('orders'))
    
    # Get order
    order = order_model.get_by_id(order_id)
    if not order or str(order['user_id']) != current_user.id:
        flash('الطلب غير موجود أو غير مصرح لك بالوصول', 'error')
        return redirect(url_for('orders'))
    
    # Get order items with product details
    order_items = []
    for item in order['items']:
        product = product_model.get_by_id(item['product_id'])
        if product:
            order_items.append({
                'product': product,
                'quantity': item['quantity'],
                'total': product['price'] * item['quantity']
            })
    
    return render_template(
        'order_confirmation.html', 
        order=order,
        order_items=order_items
    )

@app.route('/orders')
@login_required
def orders():
    """User orders page with filtering"""
    status_filter = request.args.get('status', '')
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    # Get user orders with filtering and pagination
    orders = order_model.get_by_user(
        user_id=current_user.id,
        status=status_filter,
        page=page,
        per_page=per_page
    )
    
    # Get total count for pagination
    total_orders = order_model.count_by_user(
        user_id=current_user.id,
        status=status_filter
    )
    
    # Calculate pagination
    total_pages = (total_orders + per_page - 1) // per_page
    
    return render_template(
        'orders.html',
        orders=orders,
        status_filter=status_filter,
        page=page,
        total_pages=total_pages
    )

@app.route('/login', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def login():
    """User login with rate limiting"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Validate input
        if not email or not password:
            flash('يرجى إدخال البريد الإلكتروني وكلمة المرور', 'error')
            return render_template('login.html')
        
        # Check if user exists
        user_data = user_model.get_by_email(email)
        if user_data and check_password_hash(user_data['password'], password):
            # Check if account is active
            if not user_data.get('is_active', True):
                flash('تم تعطيل حسابك، يرجى الاتصال بالدعم', 'error')
                return render_template('login.html')
            
            user = User(user_data)
            login_user(user, remember=True)
            
            # Update last login
            user_model.update(user_data['_id'], {'last_login': datetime.utcnow()})
            
            # Log successful login
            logger.info(f"User {email} logged in successfully")
            
            # Redirect to next page or home
            next_page = request.args.get('next')
            if not next_page or '//' in next_page or 'javascript:' in next_page:
                next_page = url_for('index')
            return redirect(next_page)
        else:
            # Log failed login attempt
            logger.warning(f"Failed login attempt for email: {email}")
            flash('البريد الإلكتروني أو كلمة المرور غير صحيحة', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
@limiter.limit("3 per hour")
def register():
    """User registration with validation"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validate input
        errors = []
        if not name:
            errors.append('يرجى إدخال الاسم')
        if not email or '@' not in email:
            errors.append('يرجى إدخال بريد إلكتروني صحيح')
        if not password or len(password) < 8:
            errors.append('يجب أن تكون كلمة المرور على الأقل 8 أحرف')
        if password != confirm_password:
            errors.append('كلمتا المرور غير متطابقتين')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('register.html', name=name, email=email)
        
        # Check if user already exists
        if user_model.get_by_email(email):
            flash('البريد الإلكتروني مستخدم بالفعل', 'error')
            return render_template('register.html', name=name, email=email)
        
        # Create user
        hashed_password = generate_password_hash(password)
        user_data = {
            'name': name,
            'email': email,
            'password': hashed_password,
            'is_admin': False,
            'is_active': True,
            'created_at': datetime.utcnow(),
            'last_login': None
        }
        
        # Add to database
        user_id = user_model.create(user_data)
        
        # Log registration
        logger.info(f"New user registered: {email} (ID: {user_id})")
        
        # Flash success message
        flash('تم إنشاء الحساب بنجاح، يرجى تسجيل الدخول', 'success')
        
        # Redirect to login
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    """User logout"""
    user_id = current_user.id
    logout_user()
    
    # Log logout
    logger.info(f"User {user_id} logged out")
    
    # Flash message
    flash('تم تسجيل الخروج بنجاح', 'success')
    
    return redirect(url_for('index'))

# API Endpoints (for potential mobile app or AJAX)
@app.route('/api/v1/products', methods=['GET'])
@api_key_required
def api_get_products():
    """API endpoint to get products (for mobile app or AJAX)"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    category = request.args.get('category', '')
    
    # Get products
    if category:
        products = product_model.get_by_category(category)
    else:
        products = product_model.get_all()
    
    # Sort products
    sort_by = request.args.get('sort', 'newest')
    if sort_by == 'price-low':
        products = sorted(products, key=lambda x: x['price'])
    elif sort_by == 'price-high':
        products = sorted(products, key=lambda x: x['price'], reverse=True)
    elif sort_by == 'newest':
        products = sorted(products, key=lambda x: x.get('_id'), reverse=True)
    
    # Paginate
    start = (page - 1) * per_page
    end = start + per_page
    paginated_products = products[start:end]
    
    # Format response
    response = {
        'data': [{
            'id': str(product['_id']),
            'name': product['name'],
            'description': product['description'],
            'price': product['price'],
            'image_url': product.get('image_url', ''),
            'category': product.get('category', ''),
            'stock': product.get('stock', 0),
            'created_at': product.get('created_at', datetime.utcnow()).isoformat()
        } for product in paginated_products],
        'meta': {
            'page': page,
            'per_page': per_page,
            'total': len(products),
            'total_pages': (len(products) + per_page - 1) // per_page
        }
    }
    
    return jsonify(response)

@app.route('/api/v1/cart', methods=['GET'])
@login_required
@api_key_required
def api_get_cart():
    """API endpoint to get user cart"""
    cart_items = []
    total = 0
    
    if 'cart' in session:
        for item in session['cart']:
            product = product_model.get_by_id(item['product_id'])
            if product:
                item_total = product['price'] * item['quantity']
                total += item_total
                cart_items.append({
                    'product_id': str(product['_id']),
                    'name': product['name'],
                    'price': product['price'],
                    'quantity': item['quantity'],
                    'total': item_total,
                    'image_url': product.get('image_url', '')
                })
    
    return jsonify({
        'items': cart_items,
        'total': total,
        'count': len(cart_items)
    })

# Admin routes
@app.route('/admin')
@login_required
@admin_required
def admin():
    """Admin dashboard with analytics"""
    # Get statistics
    total_products = product_model.count_all()
    total_orders = order_model.count_all()
    total_users = user_model.count_all()
    pending_orders = order_model.count_by_status('pending')
    
    # Get recent activity
    recent_orders = order_model.get_recent(5)
    recent_users = user_model.get_recent(5)
    
    # Get sales data for chart
    sales_data = order_model.get_sales_data(days=30)
    
    return render_template(
        'admin/index.html',
        total_products=total_products,
        total_orders=total_orders,
        total_users=total_users,
        pending_orders=pending_orders,
        recent_orders=recent_orders,
        recent_users=recent_users,
        sales_data=sales_data
    )

@app.route('/admin/products')
@login_required
@admin_required
def admin_products():
    """Admin products management"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    category = request.args.get('category', '')
    
    # Get products with pagination
    products = product_model.get_all_with_pagination(
        page=page,
        per_page=per_page,
        category=category
    )
    
    # Get total count
    total_products = product_model.count_all(category=category)
    
    # Calculate pagination
    total_pages = (total_products + per_page - 1) // per_page
    
    # Get all categories for filter
    categories = product_model.get_all_categories()
    
    return render_template(
        'admin/products.html',
        products=products,
        page=page,
        total_pages=total_pages,
        category=category,
        categories=categories
    )

@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    """Admin users management"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    role = request.args.get('role', '')
    
    # Get users with pagination
    users = user_model.get_all_with_pagination(
        page=page,
        per_page=per_page,
        role=role
    )
    
    # Get total count
    total_users = user_model.count_all(role=role)
    
    # Calculate pagination
    total_pages = (total_users + per_page - 1) // per_page
    
    return render_template(
        'admin/users.html',
        users=users,
        page=page,
        total_pages=total_pages,
        role=role
    )

@app.route('/admin/orders')
@login_required
@admin_required
def admin_orders():
    """Admin orders management"""
    page = request.args.get('page', 1, type=int)
    per_page = 10
    status = request.args.get('status', '')
    
    # Get orders with pagination
    orders = order_model.get_all_with_pagination(
        page=page,
        per_page=per_page,
        status=status
    )
    
    # Get total count
    total_orders = order_model.count_all(status=status)
    
    # Calculate pagination
    total_pages = (total_orders + per_page - 1) // per_page
    
    return render_template(
        'admin/orders.html',
        orders=orders,
        page=page,
        total_pages=total_pages,
        status=status
    )

@app.route('/admin/add_product', methods=['GET', 'POST'])
@login_required
@admin_required
def add_product():
    """Admin add product with validation"""
    if request.method == 'POST':
        # Get form data
        name = request.form.get('name')
        description = request.form.get('description')
        price = float(request.form.get('price', 0))
        image_url = request.form.get('image_url', '')
        category = request.form.get('category', '')
        stock = int(request.form.get('stock', 0))
        tags = request.form.get('tags', '').split(',')
        
        # Validate input
        errors = []
        if not name:
            errors.append('يرجى إدخال اسم المنتج')
        if price <= 0:
            errors.append('يجب أن يكون السعر أكبر من الصفر')
        if not category:
            errors.append('يرجى تحديد فئة المنتج')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('admin/add_product.html', **request.form)
        
        # Create product data
        product_data = {
            'name': name,
            'description': description,
            'price': price,
            'image_url': image_url,
            'category': category,
            'stock': stock,
            'tags': [tag.strip() for tag in tags if tag.strip()],
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow(),
            'view_count': 0,
            'sales_count': 0,
            'average_rating': 0,
            'reviews_count': 0
        }
        
        # Add to database
        product_id = product_model.create(product_data)
        
        # Log product creation
        logger.info(f"Admin {current_user.id} added new product: {name} (ID: {product_id})")
        
        # Flash success message
        flash('تمت إضافة المنتج بنجاح', 'success')
        
        # Redirect to products list
        return redirect(url_for('admin_products'))
    
    # GET request - show form
    categories = product_model.get_all_categories()
    return render_template('admin/add_product.html', categories=categories)

@app.route('/admin/edit_product/<product_id>', methods=['GET', 'POST'])
@login_required
@admin_required
@validate_product_id
def edit_product(product_id):
    """Admin edit product"""
    product = product_model.get_by_id(product_id)
    if not product:
        flash('المنتج غير موجود', 'error')
        return redirect(url_for('admin_products'))
    
    if request.method == 'POST':
        # Get form data
        name = request.form.get('name')
        description = request.form.get('description')
        price = float(request.form.get('price', 0))
        image_url = request.form.get('image_url', '')
        category = request.form.get('category', '')
        stock = int(request.form.get('stock', 0))
        tags = request.form.get('tags', '').split(',')
        
        # Validate input
        errors = []
        if not name:
            errors.append('يرجى إدخال اسم المنتج')
        if price <= 0:
            errors.append('يجب أن يكون السعر أكبر من الصفر')
        if not category:
            errors.append('يرجى تحديد فئة المنتج')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('admin/edit_product.html', product=product, **request.form)
        
        # Update product data
        product_data = {
            'name': name,
            'description': description,
            'price': price,
            'image_url': image_url,
            'category': category,
            'stock': stock,
            'tags': [tag.strip() for tag in tags if tag.strip()],
            'updated_at': datetime.utcnow()
        }
        
        # Update in database
        product_model.update(product_id, product_data)
        
        # Log product update
        logger.info(f"Admin {current_user.id} updated product: {name} (ID: {product_id})")
        
        # Flash success message
        flash('تم تحديث المنتج بنجاح', 'success')
        
        # Redirect to products list
        return redirect(url_for('admin_products'))
    
    # GET request - show form
    categories = product_model.get_all_categories()
    return render_template('admin/edit_product.html', product=product, categories=categories)

@app.route('/admin/delete_product/<product_id>', methods=['POST'])
@login_required
@admin_required
@validate_product_id
def delete_product(product_id):
    """Admin delete product"""
    # Check if product exists
    product = product_model.get_by_id(product_id)
    if not product:
        flash('المنتج غير موجود', 'error')
        return redirect(url_for('admin_products'))
    
    # Delete product
    product_model.delete(product_id)
    
    # Log product deletion
    logger.info(f"Admin {current_user.id} deleted product: {product['name']} (ID: {product_id})")
    
    # Flash success message
    flash('تم حذف المنتج بنجاح', 'success')
    
    return redirect(url_for('admin_products'))

@app.route('/admin/update_order_status', methods=['POST'])
@login_required
@admin_required
def update_order_status():
    """Admin update order status"""
    order_id = request.form.get('order_id')
    status = request.form.get('status')
    
    # Validate order ID
    if not ObjectId.is_valid(order_id):
        return jsonify({'error': 'Invalid order ID'}), 400
    
    # Validate status
    valid_statuses = ['pending', 'processing', 'shipped', 'delivered', 'cancelled']
    if status not in valid_statuses:
        return jsonify({'error': 'Invalid status'}), 400
    
    # Update order status
    result = order_model.update_status(order_id, status)
    
    if result.modified_count > 0:
        # Log status update
        logger.info(f"Admin {current_user.id} updated order {order_id} status to {status}")
        
        # Get order to send notification to user
        order = order_model.get_by_id(order_id)
        if order:
            # Here you would normally send a notification to the user
            pass
        
        return jsonify({'success': True, 'message': 'تم تحديث حالة الطلب'})
    
    return jsonify({'error': 'Failed to update order status'}), 500

@app.route('/admin/toggle_user_active/<user_id>', methods=['POST'])
@login_required
@admin_required
def toggle_user_active(user_id):
    """Admin toggle user active status"""
    # Validate user ID
    if not ObjectId.is_valid(user_id):
        flash('معرف المستخدم غير صالح', 'error')
        return redirect(url_for('admin_users'))
    
    # Get user
    user = user_model.get_by_id(user_id)
    if not user:
        flash('المستخدم غير موجود', 'error')
        return redirect(url_for('admin_users'))
    
    # Toggle active status
    new_status = not user.get('is_active', True)
    user_model.update(user_id, {'is_active': new_status})
    
    # Log status change
    logger.info(f"Admin {current_user.id} {'activated' if new_status else 'deactivated'} user {user_id}")
    
    # Flash message
    flash(f'تم {"تفعيل" if new_status else "تعطيل"} الحساب بنجاح', 'success')
    
    return redirect(url_for('admin_users'))

@app.route('/newsletter', methods=['POST'])
@limiter.limit("5 per day")
def newsletter_subscribe():
    """Newsletter subscription with validation"""
    email = request.form.get('email')
    
    # Validate email
    if not email or '@' not in email:
        return '<div class="alert alert-error">يرجى إدخال بريد إلكتروني صحيح</div>'
    
    # Check if email already subscribed
    if user_model.is_newsletter_subscribed(email):
        return '<div class="alert alert-warning">أنت مشترك بالفعل في النشرة البريدية</div>'
    
    # Add to newsletter subscribers
    user_model.add_newsletter_subscriber(email)
    
    # Log subscription
    logger.info(f"New newsletter subscription: {email}")
    
    return '<div class="alert alert-success">شكراً لاشتراكك في نشرتنا البريدية!</div>'

@app.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    try:
        # Check database connection
        db_status = product_model.check_connection()
        
        # Check if we can write to database
        test_write = True
        try:
            product_model.create({
                'name': 'Test Product',
                'price': 0,
                'category': 'test'
            })
            # Clean up
            product_model.delete_last_test_product()
        except Exception as e:
            test_write = False
            logger.error(f"Database write test failed: {str(e)}")
        
        # Check response time
        start_time = datetime.utcnow()
        # Simulate some work
        product_model.get_all(limit=1)
        response_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        status = {
            'status': 'healthy' if db_status and test_write else 'unhealthy',
            'database': 'connected' if db_status else 'disconnected',
            'database_write': 'successful' if test_write else 'failed',
            'response_time_ms': round(response_time, 2),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        return jsonify(status), 200 if db_status and test_write else 500
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}", exc_info=True)
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# Maintenance mode
@app.before_request
def check_maintenance_mode():
    """Check if maintenance mode is enabled"""
    if app.config.get('MAINTENANCE_MODE', False):
        if not (request.endpoint == 'maintenance' or request.path.startswith('/static/')):
            return redirect(url_for('maintenance'))

@app.route('/maintenance')
def maintenance():
    """Maintenance mode page"""
    return render_template('maintenance.html'), 503

if __name__ == '__main__':
    # Check if we're in debug mode
    debug_mode = app.config.get('DEBUG', False)
    
    # Set up logging
    if not debug_mode:
        # In production, log to file
        file_handler = logging.FileHandler('flask_app.log')
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        app.logger.addHandler(file_handler)
        app.logger.setLevel(logging.INFO)
        app.logger.info('E-commerce application startup')
    
    # Run the app
    app.run(
        host=app.config.get('HOST', '0.0.0.0'),
        port=app.config.get('PORT', 5000),
        debug=debug_mode,
        threaded=True
    )
