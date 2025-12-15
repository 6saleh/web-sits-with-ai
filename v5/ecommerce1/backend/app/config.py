import os
from dotenv import load_dotenv

load_dotenv() # Load environment variables from .env file

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'A_SECURE_AND_COMPLEX_SECRET_KEY_REPLACE_ME_IN_PROD')
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/ecommerce_db')
    MONGO_DB_NAME = os.getenv('MONGO_DB_NAME', 'ecommerce_db')
