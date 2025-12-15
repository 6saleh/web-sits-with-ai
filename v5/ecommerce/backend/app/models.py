from pymongo import MongoClient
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
                # Test connection with a simple command
                self.client.admin.command('ping') 
                self.db = self.client[db_name]
                print(f"MongoDB connection successful to DB: {db_name}")
            except Exception as e:
                print(f"MongoDB connection failed: {e}")
                self.client = None # Ensure client is None if connection fails
                raise ConnectionError(f"Could not connect to MongoDB at {mongo_uri}. Error: {e}")
        
    def get_collection(self, name):
        if self.db is None:
            # Re-attempt connection or raise a clear error if not initialized
            # In a web context, app context might be available, but here we assume direct call
            # This logic should ideally be inside `init_db` for app startup.
            # For model instances, if db is None, it means init_db failed or wasn't called.
            raise Exception("Database not initialized. Ensure create_app() is called and MongoDB is running.")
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
            # For 'newest', we typically sort by _id descending (as ObjectId's embed creation time)
            if sort_by == 'newest':
                cursor = cursor.sort('_id', -1)
            else:
                cursor = cursor.sort(sort_by, order)
        if skip:
            cursor = cursor.skip(skip)
        if limit:
            cursor = cursor.limit(limit)
        return list(cursor)
    
    def get_by_id(self, product_id):
        try:
            return self.collection.find_one({'_id': ObjectId(product_id)})
        except Exception: # Handle invalid ObjectId format
            return None
    
    def update(self, product_id, data):
        try:
            return self.collection.update_one(
                {'_id': ObjectId(product_id)},
                {'$set': data}
            )
        except Exception:
            return None
    
    def delete(self, product_id):
        try:
            return self.collection.delete_one({'_id': ObjectId(product_id)})
        except Exception:
            return None
    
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
            if sort_by == 'newest':
                cursor = cursor.sort('_id', -1)
            else:
                cursor = cursor.sort(sort_by, order)
        if skip:
            cursor = cursor.skip(skip)
        if limit:
            cursor = cursor.limit(limit)
        return list(cursor)
    
    def get_related_products(self, product_id, category, limit=4):
        try:
            return list(self.collection.find({
                '_id': {'$ne': ObjectId(product_id)}, # Exclude current product
                'category': category
            }).limit(limit))
        except Exception:
            return [] # Return empty list if product_id is invalid or other error

class User:
    def __init__(self):
        self.collection = db.get_collection('users')
    
    def create(self, data):
        return self.collection.insert_one(data)
    
    def get_by_email(self, email):
        return self.collection.find_one({'email': email})
    
    def get_by_id(self, user_id):
        try:
            return self.collection.find_one({'_id': ObjectId(user_id)})
        except Exception: # Handle invalid ObjectId format
            return None
    
    def make_admin(self, user_id):
        try:
            return self.collection.update_one(
                {'_id': ObjectId(user_id)},
                {'$set': {'is_admin': True}}
            )
        except Exception:
            return None

class Order:
    def __init__(self):
        self.collection = db.get_collection('orders')
    
    def create(self, data):
        return self.collection.insert_one(data)
    
    def get_by_user(self, user_id):
        try:
            # Ensure user_id is converted to ObjectId for querying
            return list(self.collection.find({'user_id': ObjectId(user_id)}).sort('created_at', -1))
        except Exception:
            return []
    
    def get_all(self):
        return list(self.collection.find().sort('created_at', -1))
    
    def update_status(self, order_id, status):
        try:
            return self.collection.update_one(
                {'_id': ObjectId(order_id)},
                {'$set': {'status': status}}
            )
        except Exception:
            return None
