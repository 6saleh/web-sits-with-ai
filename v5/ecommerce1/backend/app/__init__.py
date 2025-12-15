from flask import Flask
from .config import Config
from .routes import api_bp
from flask_cors import CORS
from pymongo import MongoClient
import os

# Database initialization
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
            db_name = app.config.get('MONGO_DB_NAME', 'ecommerce')
            try:
                self.client = MongoClient(mongo_uri)
                self.client.admin.command('ping') # Test connection
                self.db = self.client[db_name]
                print(f"MongoDB connection successful to DB: {db_name} at {mongo_uri}")
            except Exception as e:
                print(f"MongoDB connection failed: {e}")
                self.client = None # Ensure client is None if connection fails
                # In a real app, you might want to log this more verbosely or alert monitoring
                raise ConnectionError("Failed to connect to MongoDB. Please check MONGO_URI and MongoDB server status.")

db = Database()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Enable CORS for frontend requests
    CORS(app)

    # Initialize database
    # It's crucial that db.init_db(app) is called AFTER app.config is loaded
    with app.app_context(): # Ensure app context is available for config access
        db.init_db(app)

    # Register API blueprint
    app.register_blueprint(api_bp, url_prefix='/api')

    return app
