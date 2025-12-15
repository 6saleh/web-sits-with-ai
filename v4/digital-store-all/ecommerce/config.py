
import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key')
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/ecommerce')
    SESSION_TYPE = 'filesystem'
    PERMANENT_SESSION_LIFETIME = 1800  # 30 minutes


# ✅ أنشئ اتصال MongoDB
client = MongoClient(Config.MONGO_URI)

# ✅ اختر قاعدة البيانات
db = client.get_database()  # سيأخذ اسم DB من الـ URI (هنا ecommerce)

