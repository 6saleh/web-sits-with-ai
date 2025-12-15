from flask import Blueprint, request, jsonify
from models.product import Product

bp = Blueprint("products", __name__, url_prefix="/api/products")

@bp.route("/", methods=["GET"])
def list_products():
    # GET /api/products – جيب كل المنتجات
    products = Product.get_all()
    # convert ObjectId to string
    for p in products:
        p["_id"] = str(p["_id"])
    return jsonify(products), 200

@bp.route("/", methods=["POST"])
def add_product():
    data = request.get_json()
    # validation بسيطة جداً
    if not data.get("name") or not isinstance(data.get("price"), (int, float)):
        return jsonify({"error": "Invalid data"}), 400
    prod_id = Product.create(data)
    return jsonify({"id": str(prod_id)}), 201
