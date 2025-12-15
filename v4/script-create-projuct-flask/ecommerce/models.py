from pymongo import MongoClient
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
