from pymongo import MongoClient
from bson.objectid import ObjectId
import os

mongo = MongoClient(os.getenv("MONGO_URI"))
db = mongo.get_database()
products_collection = db["products"]

class Product:
    @staticmethod
    def create(data):
        # data dict فيه name, price, stock
        return products_collection.insert_one(data).inserted_id

    @staticmethod
    def get_all():
        return list(products_collection.find())

    @staticmethod
    def get_by_id(product_id):
        return products_collection.find_one({"_id": ObjectId(product_id)})
