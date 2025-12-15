from flask import Flask, request, jsonify
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import check_password_hash, generate_password_hash
from models.user import User   # we will create it below
from config import Config
import os

app = Flask(__name__)
app.config.from_object(Config)
jwt = JWTManager(app)

# ---------- AUTH ROUTES ----------
@app.post("/api/register", method="POST")
def register():
    data = request.get_json()
    username = data["username"].strip()
    password = data["password"]
    if User.find_by_username(username):
        return {"error": "User exists"}, 409
    hashed = generate_password_hash(password)
    uid = User.create(username, hashed)
    return {"id": str(uid)}, 201

@app.post("/api/login", method="POST")
def login():
    data = request.get_json()
    user = User.find_by_username(data["username"])
    if not user or not check_password_hash(user["password"], data["password"]):
        return {"error": "Invalid credentials"}, 401
    token = create_access_token(identity=str(user["_id"]))
    return {"access_token": token}, 200

# ---------- PROTECTED EXAMPLE ----------
@app.get("/api/me")
@jwt_required()
def me():
    user_id = get_jwt_identity()
    user = User.find_by_id(user_id)
    return {"id": str(user["_id"]), "username": user["username"]}
