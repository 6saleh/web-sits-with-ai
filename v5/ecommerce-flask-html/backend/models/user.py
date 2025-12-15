from bson.objectid import ObjectId
from pymongo import MongoClient
import os

mongo = MongoClient(os.getenv("MONGO_URI"))
db = mongo.get_database()
users = db["users"]

class User:
    @staticmethod
    def create(username, password_hash):
        return users.insert_one({"username": username, "password": password_hash}).inserted_id

    @staticmethod
    def find_by_username(username):
        return users.find_one({"username": username})

    @staticmethod
    def find_by_id(uid):
        return users.find_one({"_id": ObjectId(uid)})
