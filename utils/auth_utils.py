from flask import request, jsonify
import jwt
from config import SECRET_KEY
from datetime import datetime, timedelta


def verify_token():
    token = None
    if "Authorization" in request.headers:
        auth_header = request.headers["Authorization"]
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]

    if not token:
        return jsonify({"error": "Token missing"}), 401

    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return decoded
    except Exception:
        return jsonify({"error": "Invalid token"}), 401


def generate_token(email):
    payload = {
        "email": email,
        "exp": datetime.utcnow() + timedelta(hours=1), 
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    return token
