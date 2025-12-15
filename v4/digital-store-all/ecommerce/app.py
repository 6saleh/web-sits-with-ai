from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from models import Product, User, Order
from bson.objectid import ObjectId
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config, db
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

# تحديث مسار الصفحة الرئيسية
@app.route('/')
def index():
    # الحصول على المنتجات المميزة
    featured_products = product_model.get_featured_products(limit=6)
    
    # الحصول على المنتجات الجديدة
    new_arrivals = product_model.get_new_arrivals(limit=4)
    
    # الحصول على منتجات كل فئة
    electronics = product_model.get_by_category('إلكترونيات', limit=4)
    clothing = product_model.get_by_category('ملابس', limit=4)
    books = product_model.get_by_category('كتب', limit=4)
    furniture = product_model.get_by_category('أثاث', limit=4)
    
    # الحصول على المنتجات المخفضة
    deals = product_model.get_products_on_sale()[:3]
    
    return render_template('index.html', 
                         featured_products=featured_products,
                         new_arrivals=new_arrivals,
                         electronics=electronics,
                         clothing=clothing,
                         books=books,
                         furniture=furniture,
                         deals=deals)# تحديث مسار البحث
@app.route('/search')
def search():
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    
    if not query:
        flash('يرجى إدخال كلمة البحث', 'warning')
        return redirect(url_for('index'))
    
    products = product_model.search_products(query, category, min_price, max_price)
    
    return render_template('search_results.html', 
                         query=query,
                         products=products,
                         category=category,
                         min_price=min_price,
                         max_price=max_price)@app.route('/category/<category>')
# إضافة مسار اقتراحات البحث
@app.route('/search-suggestions')
def search_suggestions():
    query = request.args.get('q', '')
    
    if len(query) < 2:
        return jsonify([])
    
    # الحصول على أسماء المنتجات التي تطابق البحث
    products = product_model.search(query)
    suggestions = []
    
    for product in products[:5]:  # الحد الأقصى 5 اقتراحات
        suggestions.append(product['name'])
    
    return jsonify(suggestions)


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

# تحديث دالة add_to_cart
@app.route('/add_to_cart', methods=['POST'])
@login_required
def add_to_cart():
    product_id = request.form.get('product_id')
    quantity = int(request.form.get('quantity', 1))
    
    product = product_model.get_by_id(product_id)
    if not product:
        flash('المنتج غير موجود', 'error')
        return redirect(url_for('index'))
    
    if 'cart' not in session:
        session['cart'] = []
    
    # Check if product already in cart
    for item in session['cart']:
        if item['product_id'] == product_id:
            item['quantity'] += quantity
            session.modified = True
            flash(f'تم تحديث كمية {product["name"]} في السلة', 'success')
            return redirect(request.referrer or url_for('index'))
    
    session['cart'].append({
        'product_id': product_id,
        'quantity': quantity
    })
    session.modified = True
    
    flash(f'تمت إضافة {product["name"]} إلى السلة', 'success')
    return redirect(request.referrer or url_for('index'))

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

# تحديث دالة category_page لدعم HTMX
@app.route('/category/<category_name>')
def category_page(category_name):
    page = request.args.get('page', 1, type=int)
    per_page = 12
    skip = (page - 1) * per_page
    
    # الحصول على معلمات التصفية
    sort_by = request.args.get('sort', 'default')
    filter_by = request.args.get('filter', 'all')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    
    # بناء استعلام البحث
    query = {'category': category_name}
    
    if filter_by == 'featured':
        query['featured'] = True
    elif filter_by == 'on-sale':
        query['old_price'] = {'$exists': True, '$ne': None}
    
    if min_price is not None:
        query['price'] = {'$gte': min_price}
    
    if max_price is not None:
        if 'price' in query:
            query['price']['$lte'] = max_price
        else:
            query['price'] = {'$lte': max_price}
    
    # الحصول على المنتجات
    products_cursor = db.get_collection('products').find(query)
    
    # الترتيب
    if sort_by == 'price-low':
        products_cursor = products_cursor.sort('price', 1)
    elif sort_by == 'price-high':
        products_cursor = products_cursor.sort('price', -1)
    elif sort_by == 'rating':
        products_cursor = products_cursor.sort('rating', -1)
    elif sort_by == 'newest':
        products_cursor = products_cursor.sort('_id', -1)
    
    products = list(products_cursor.skip(skip).limit(per_page))
    total_products = db.get_collection('products').count_documents(query)
    
    # الحصول على المنتجات المميزة في نفس الفئة
    featured_in_category = [p for p in products if p.get('featured', False)]
    
    # دعم HTMX
    if request.headers.get('HX-Request'):
        return render_template('partials/products_grid.html',
                             products=products,
                             category_name=category_name,
                             page=page,
                             total_products=total_products,
                             per_page=per_page,
                             sort_by=sort_by,
                             filter_by=filter_by,
                             min_price=min_price,
                             max_price=max_price)
    
    return render_template('category.html', 
                         category_name=category_name,
                         products=products,
                         featured_products=featured_in_category,
                         page=page,
                         total_products=total_products,
                         per_page=per_page,
                         sort_by=sort_by,
                         filter_by=filter_by,
                         min_price=min_price,
                         max_price=max_price)


@app.route('/electronics')
def electronics():
    return redirect(url_for('category_page', category_name='إلكترونيات'))

@app.route('/clothing')
def clothing():
    return redirect(url_for('category_page', category_name='ملابس'))

@app.route('/books')
def books():
    return redirect(url_for('category_page', category_name='كتب'))

@app.route('/furniture')
def furniture():
    return redirect(url_for('category_page', category_name='أثاث'))

@app.route('/featured')
def featured_products():
    page = request.args.get('page', 1, type=int)
    per_page = 12
    skip = (page - 1) * per_page
    
    products = product_model.get_featured_products(limit=per_page, skip=skip)
    total_products = len(product_model.get_featured_products())
    
    return render_template('featured.html',
                         products=products,
                         page=page,
                         total_products=total_products,
                         per_page=per_page)

# تحديث مسار العروض
@app.route('/deals')
def deals():
    products = product_model.get_products_on_sale()
    return render_template('deals.html', products=products)
# تحديث مسار الوافدين الجدد
@app.route('/new-arrivals')
def new_arrivals():
    products = product_model.get_new_arrivals(limit=12)
    return render_template('new_arrivals.html', products=products)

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
            flash('مرحباً بك! تم تسجيل دخولك بنجاح', 'success')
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
        
        flash('تم إنشاء حسابك بنجاح! يمكنك الآن تسجيل الدخول', 'success')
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

@app.route('/auth_modal')
def auth_modal():
    return render_template('auth_modal.html')

@app.route('/newsletter', methods=['POST'])
def newsletter_subscribe():
    email = request.form.get('email')
    # هنا يمكنك حفظ البريد الإلكتروني في قاعدة البيانات
    return '<div class="alert alert-success">شكراً لاشتراكك في نشرتنا البريدية!</div>'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
