from pymongo import MongoClient
from bson.objectid import ObjectId
import os
from dotenv import load_dotenv
from config import db
load_dotenv()

class Database:
    def __init__(self):
        self.client = MongoClient(os.getenv('MONGO_URI', 'mongodb://localhost:27017/ecommerce'))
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

        
# أضف هذه الدوال إلى فئة Product

    def get_by_category(self, category, limit=None, skip=0):
        """الحصول على منتجات حسب الفئة مع دعم التصفح"""
        query = {'category': category}
        if limit:
            return list(self.collection.find(query).skip(skip).limit(limit))
        return list(self.collection.find(query))

    def get_featured_products(self, limit=None, skip=0):
        """الحصول على المنتجات المميزة"""
        query = {'featured': True}
        if limit:
            return list(self.collection.find(query).skip(skip).limit(limit))
        return list(self.collection.find(query))

    def get_products_on_sale(self):
        """الحصول على المنتجات المخفضة"""
        query = {'old_price': {'$exists': True, '$ne': None}}
        return list(self.collection.find(query))

    def get_new_arrivals(self, limit=12):
        """الحصول على أحدث المنتجات"""
        return list(self.collection.find().sort('_id', -1).limit(limit))

    def get_related_products(self, product_id, category, limit=4):
        """الحصول على منتجات مشابهة"""
        return list(self.collection.find({
            '_id': {'$ne': ObjectId(product_id)},
            'category': category
        }).limit(limit))

    def search_products(self, query, category=None, min_price=None, max_price=None):
        """بحث متقدم في المنتجات"""
        search_query = {'$or': [
            {'name': {'$regex': query, '$options': 'i'}},
            {'description': {'$regex': query, '$options': 'i'}},
            {'category': {'$regex': query, '$options': 'i'}}
        ]}
        
        if category:
            search_query['category'] = category
        
        if min_price is not None:
            search_query['price'] = {'$gte': min_price}
        
        if max_price is not None:
            if 'price' in search_query:
                search_query['price']['$lte'] = max_price
            else:
                search_query['price'] = {'$lte': max_price}
        
        return list(self.collection.find(search_query))
        
# أضف هذه الدوال إلى فئة Product

    def get_new_arrivals(self, limit=12):
        """الحصول على المنتجات الجديدة"""
        return list(self.collection.find().sort('_id', -1).limit(limit))

    def get_products_on_sale(self):
        """الحصول على المنتجات المخفضة"""
        return list(self.collection.find({'old_price': {'$exists': True, '$ne': None}}))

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



