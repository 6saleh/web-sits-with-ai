from flask import Blueprint, jsonify, request, current_app
from .models import Product, User, Order, db
from bson.objectid import ObjectId
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
from functools import wraps

api_bp = Blueprint('api', __name__)

# Initialize models
product_model = Product()
user_model = User()
order_model = Order()

# JWT Token decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'x-access-token' in request.headers:
            token = request.headers['x-access-token']
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        try:
            # decoding the token
            # Use current_app.config['SECRET_KEY'] to access the secret key
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
            current_user_data = user_model.get_by_id(data['user_id'])
            if not current_user_data:
                return jsonify({'message': 'Token is invalid or user not found!'}), 401
            # Add user object to request context
            request.current_user = current_user_data
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired!'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Token is invalid!'}), 401
        except Exception as e:
            # Catch other potential errors during token processing
            return jsonify({'message': f'Error processing token: {e}'}), 500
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
    if not doc:
        return doc
    
    # Create a mutable copy
    serialized = dict(doc)
    
    if '_id' in serialized:
        serialized['_id'] = str(serialized['_id'])
    
    # Handle nested ObjectIds in 'items' (e.g., in order documents)
    if 'items' in serialized and isinstance(serialized['items'], list):
        new_items = []
        for item in serialized['items']:
            new_item = dict(item) # Create mutable copy of item
            if 'product_id' in new_item and isinstance(new_item['product_id'], ObjectId):
                new_item['product_id'] = str(new_item['product_id'])
            # If product data is embedded and has an _id, serialize it
            if 'product' in new_item and isinstance(new_item['product'], dict) and '_id' in new_item['product'] and isinstance(new_item['product']['_id'], ObjectId):
                new_item['product']['_id'] = str(new_item['product']['_id'])
            new_items.append(new_item)
        serialized['items'] = new_items

    if 'user_id' in serialized and isinstance(serialized['user_id'], ObjectId):
        serialized['user_id'] = str(serialized['user_id'])
    
    # Convert datetime objects to string
    for key, value in serialized.items():
        if isinstance(value, datetime.datetime):
            serialized[key] = value.isoformat() # ISO format for easy parsing in JS
    
    return serialized

# --- Product Endpoints ---
@api_bp.route('/products', methods=['GET'])
def get_products():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 12, type=int)
    category = request.args.get('category', None)
    search_query = request.args.get('q', None)
    sort_by = request.args.get('sort_by', None) # e.g., 'price' or 'newest'
    sort_order = request.args.get('sort_order', 'asc') # 'asc' or 'desc'

    skip = (page - 1) * per_page
    # MongoDB sort order: 1 for ascending, -1 for descending
    order_val = 1 if sort_order == 'asc' else -1

    products = []
    if search_query:
        products = product_model.search(search_query)
    elif category:
        products = product_model.get_by_category(category, limit=per_page, skip=skip, sort_by=sort_by, order=order_val)
    else:
        products = product_model.get_all(limit=per_page, skip=skip, sort_by=sort_by, order=order_val)
    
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
        return jsonify({'message': 'Missing data. Name, email, and password are required.'}), 400

    if user_model.get_by_email(email):
        return jsonify({'message': 'User with this email already exists.'}), 409

    hashed_password = generate_password_hash(password)
    user_data = {
        'name': name,
        'email': email,
        'password': hashed_password,
        'is_admin': False
    }
    try:
        user_model.create(user_data)
        return jsonify({'message': 'User registered successfully!'}), 201
    except Exception as e:
        return jsonify({'message': f'Error during registration: {e}'}), 500

@api_bp.route('/login', methods=['POST'])
def login():
    auth = request.get_json()
    email = auth.get('email')
    password = auth.get('password')

    if not email or not password:
        return jsonify({'message': 'Email and password are required.'}), 400

    user_data = user_model.get_by_email(email)
    if not user_data or not check_password_hash(user_data['password'], password):
        return jsonify({'message': 'Invalid email or password.'}), 401

    # Generate JWT Token
    token = jwt.encode({
        'user_id': str(user_data['_id']),
        'is_admin': user_data.get('is_admin', False),
        'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=120) # Token expires in 120 minutes (2 hours)
    }, current_app.config['SECRET_KEY'], algorithm="HS256")

    return jsonify({
        'message': 'Login successful!',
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
@api_bp.route('/checkout', methods=['POST'])
@token_required
def checkout():
    data = request.get_json()
    cart_items = data.get('cart_items') # Expecting list of {product_id, quantity}
    user_id = request.current_user['_id'] # Get user_id from token

    if not cart_items:
        return jsonify({'message': 'Cart is empty. Cannot checkout.'}), 400
    
    order_total = 0
    processed_items = []
    
    for item in cart_items:
        product_id = item.get('product_id')
        quantity = item.get('quantity')
        
        if not product_id or not isinstance(quantity, int) or quantity <= 0:
            print(f"Skipping invalid cart item: {item}")
            continue 

        product = product_model.get_by_id(product_id)
        if product:
            item_total = product['price'] * quantity
            order_total += item_total
            processed_items.append({
                'product_id': ObjectId(product_id), # Store as ObjectId
                'quantity': quantity,
                'price_at_purchase': product['price'], # Store price at time of purchase
                'name': product['name'], # Store product name for order history
                'image_url': product.get('image_url') # Store image URL
            })
        else:
            print(f"Product with ID {product_id} not found in database.")
    
    if not processed_items:
        return jsonify({'message': 'No valid items in cart to checkout.'}), 400

    order_data = {
        'user_id': ObjectId(user_id),
        'items': processed_items,
        'status': 'pending',
        'total': order_total,
        'created_at': datetime.datetime.utcnow()
    }
    try:
        order_model.create(order_data)
        return jsonify({'message': 'Order placed successfully!'}), 201
    except Exception as e:
        return jsonify({'message': f'Error placing order: {e}'}), 500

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
        return jsonify({'message': 'Missing product data. Name, description, price, and category are required.'}), 400
    
    try:
        price = float(price)
    except ValueError:
        return jsonify({'message': 'Invalid price format. Price must be a number.'}), 400

    product_data = {
        'name': name,
        'description': description,
        'price': price,
        'image_url': image_url,
        'category': category
    }
    try:
        product_model.create(product_data)
        return jsonify({'message': 'Product added successfully!'}), 201
    except Exception as e:
        return jsonify({'message': f'Error adding product: {e}'}), 500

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
        return jsonify({'message': 'Status is required.'}), 400
    
    try:
        result = order_model.update_status(order_id, status)
        if result and result.matched_count > 0:
            return jsonify({'message': 'Order status updated successfully!'}), 200
        else:
            return jsonify({'message': 'Order not found or status already set.'}), 404
    except Exception as e:
        return jsonify({'message': f'Error updating order status: {e}'}), 500

# Simple newsletter endpoint (no validation/DB for simplicity)
@api_bp.route('/newsletter/subscribe', methods=['POST'])
def newsletter_subscribe():
    data = request.get_json()
    email = data.get('email')
    if not email:
        return jsonify({'message': 'Email is required.'}), 400
    # In a real app, you would save this email to a database
    print(f"Newsletter subscription request for: {email}")
    return jsonify({'message': 'Thanks for subscribing!'}), 200
