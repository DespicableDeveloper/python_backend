from flask import Blueprint, request, jsonify
from firebase import db 
from passlib.hash import scrypt
import jwt
from datetime import datetime, timedelta

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
SECRET_KEY = "Team_IU" 



def verify_scrypt_password(stored_password_hash, provided_password):
    try:
        return scrypt.verify(provided_password, stored_password_hash)
    except Exception as e:
        print("Password Verify Error:", e)
        return False


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400


    users_ref = db.collection("users").where("email", "==", email).stream()

    user = None
    for u in users_ref:
        user_data = u.to_dict()
        user_data["id"] = u.id 
        user = user_data
        break

    if not user:
        return jsonify({"error": "User not found"}), 404


    if not verify_scrypt_password(user["password"], password):
        return jsonify({"error": "Invalid credentials"}), 401


    payload = {
        "user_id": user["id"],
        "email": user["email"],
        "role": user["role"],
        "exp": datetime.utcnow() + timedelta(hours=12),
    }

    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")

    return jsonify({
        "token": token,
        "user": {
            "id": user["id"],
            "email": user["email"],
            "role": user["role"],
        },
    }), 200


@auth_bp.route("/verify", methods=["GET"])
def verify_token():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return jsonify({"valid": True, "user": payload}), 200
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "Token expired"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "Invalid token"}), 401
