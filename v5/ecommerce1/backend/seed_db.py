from app import create_app, db
from app.models import Product, User, Order # Ensure you import your models
from werkzeug.security import generate_password_hash
import datetime
from bson.objectid import ObjectId # Import ObjectId for consistency

def seed_database():
    """Populates the MongoDB with sample data."""
    app = create_app() # Create app context for database initialization

    with app.app_context():
        # Ensure database is initialized
        db.init_db(app)

        # Get collection instances
        product_collection = db.get_collection('products')
        user_collection = db.get_collection('users')
        order_collection = db.get_collection('orders')

        print("Dropping existing collections...")
        product_collection.drop()
        user_collection.drop()
        order_collection.drop()
        print("Collections dropped.")

        print("Seeding sample products...")
        products_data = [
            {
                'name': 'هاتف ذكي ألترا',
                'description': 'أحدث هاتف ذكي بميزات متطورة وكاميرا عالية الدقة.',
                'price': 2999.99,
                'image_url': 'https://placehold.co/600x600/2563EB/FFFFFF?text=Smartphone',
                'category': 'electronics'
            },
            {
                'name': 'سماعات رأس لاسلكية',
                'description': 'تجربة صوت غامرة مع إلغاء الضوضاء النشط وعمر بطارية طويل.',
                'price': 599.50,
                'image_url': 'https://placehold.co/600x600/34D399/FFFFFF?text=Headphones',
                'category': 'electronics'
            },
            {
                'name': 'قميص رجالي قطني',
                'description': 'قميص مريح وعصري مصنوع من القطن المصري الفاخر.',
                'price': 120.00,
                'image_url': 'https://placehold.co/600x600/EF4444/FFFFFF?text=T-Shirt',
                'category': 'clothing'
            },
            {
                'name': 'فستان سهرة أنيق',
                'description': 'فستان سهرة طويل بتصميم فريد ومناسبات خاصة.',
                'price': 750.00,
                'image_url': 'https://placehold.co/600x600/F97316/FFFFFF?text=Dress',
                'category': 'clothing'
            },
            {
                'name': 'كرسي مكتب مريح',
                'description': 'كرسي مريح مصمم لدعم الظهر لساعات طويلة من العمل.',
                'price': 450.75,
                'image_url': 'https://placehold.co/600x600/8B5CF6/FFFFFF?text=Office+Chair',
                'category': 'furniture'
            },
            {
                'name': 'طاولة قهوة خشبية',
                'description': 'طاولة قهوة بتصميم عصري وخشب زان طبيعي عالي الجودة.',
                'price': 300.00,
                'image_url': 'https://placehold.co/600x600/EC4899/FFFFFF?text=Coffee+Table',
                'category': 'furniture'
            },
            {
                'name': 'رواية تاريخية',
                'description': 'رواية مشوقة تأخذك في رحلة عبر الزمن مع شخصيات تاريخية عظيمة.',
                'price': 55.00,
                'image_url': 'https://placehold.co/600x600/10B981/FFFFFF?text=Historical+Novel',
                'category': 'books'
            },
            {
                'name': 'كتاب طبخ صحي',
                'description': 'أكثر من 100 وصفة صحية ولذيذة لوجباتك اليومية.',
                'price': 70.00,
                'image_url': 'https://placehold.co/600x600/FCD34D/333333?text=Cookbook',
                'category': 'books'
            },
             {
                'name': 'شاشة ألعاب 27 بوصة',
                'description': 'شاشة فائقة السرعة مع معدل تحديث 144Hz لتجربة لعب لا مثيل لها.',
                'price': 1500.00,
                'image_url': 'https://placehold.co/600x600/3B82F6/FFFFFF?text=Gaming+Monitor',
                'category': 'electronics'
            },
            {
                'name': 'فأرة لاسلكية احترافية',
                'description': 'فأرة دقيقة ومريحة للمحترفين والألعاب.',
                'price': 180.00,
                'image_url': 'https://placehold.co/600x600/8B5CF6/FFFFFF?text=Wireless+Mouse',
                'category': 'electronics'
            },
            {
                'name': 'جاكيت شتوي رجالي',
                'description': 'جاكيت أنيق ودافئ، مثالي للأجواء الباردة.',
                'price': 350.00,
                'image_url': 'https://placehold.co/600x600/60A5FA/FFFFFF?text=Winter+Jacket',
                'category': 'clothing'
            },
            {
                'name': 'حذاء رياضي نسائي',
                'description': 'حذاء مريح وخفيف الوزن للتمارين اليومية والجري.',
                'price': 220.00,
                'image_url': 'https://placehold.co/600x600/F472B6/FFFFFF?text=Sports+Shoes',
                'category': 'clothing'
            }
        ]
        product_collection.insert_many(products_data)
        print(f"Seeded {len(products_data)} products.")

        print("Seeding sample users...")
        # Regular user
        hashed_password_user = generate_password_hash('password123')
        user_data = {
            'name': 'مستخدم تجريبي',
            'email': 'user@example.com',
            'password': hashed_password_user,
            'is_admin': False
        }
        user_result = user_collection.insert_one(user_data)
        user_id = user_result.inserted_id
        print(f"Seeded user: {user_data['email']}")

        # Admin user
        hashed_password_admin = generate_password_hash('admin123')
        admin_data = {
            'name': 'المسؤول',
            'email': 'admin@example.com',
            'password': hashed_password_admin,
            'is_admin': True
        }
        admin_result = user_collection.insert_one(admin_data)
        admin_id = admin_result.inserted_id
        print(f"Seeded admin user: {admin_data['email']}")

        print("Seeding sample orders...")
        # Fetch some product IDs for orders
        seeded_products = list(product_collection.find({}, {'_id': 1, 'name': 1, 'price': 1, 'image_url': 1}).limit(3))
        if len(seeded_products) < 3:
            print("Not enough products to create sample orders. Please add more products manually or extend seed_db.py.")
        else:
            order_data_user = {
                'user_id': user_id,
                'items': [
                    {
                        'product_id': seeded_products[0]['_id'],
                        'quantity': 1,
                        'price_at_purchase': seeded_products[0]['price'],
                        'name': seeded_products[0]['name'],
                        'image_url': seeded_products[0]['image_url']
                    },
                    {
                        'product_id': seeded_products[1]['_id'],
                        'quantity': 2,
                        'price_at_purchase': seeded_products[1]['price'],
                        'name': seeded_products[1]['name'],
                        'image_url': seeded_products[1]['image_url']
                    }
                ],
                'status': 'processing',
                'total': (seeded_products[0]['price'] * 1) + (seeded_products[1]['price'] * 2),
                'created_at': datetime.datetime.utcnow() - datetime.timedelta(days=5)
            }
            order_collection.insert_one(order_data_user)
            print(f"Seeded order for user {user_id}")

            order_data_admin = {
                'user_id': admin_id,
                'items': [
                    {
                        'product_id': seeded_products[2]['_id'],
                        'quantity': 1,
                        'price_at_purchase': seeded_products[2]['price'],
                        'name': seeded_products[2]['name'],
                        'image_url': seeded_products[2]['image_url']
                    }
                ],
                'status': 'pending',
                'total': seeded_products[2]['price'] * 1,
                'created_at': datetime.datetime.utcnow() - datetime.timedelta(days=2)
            }
            order_collection.insert_one(order_data_admin)
            print(f"Seeded order for admin {admin_id}")

        print("Database seeding complete!")

if __name__ == '__main__':
    seed_database()
