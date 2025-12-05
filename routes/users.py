from flask import Blueprint, request, jsonify
from firebase import db
from werkzeug.security import generate_password_hash, check_password_hash
import uuid
from utils.auth_utils import generate_token
from werkzeug.utils import secure_filename
from datetime import datetime
import os


users_bp = Blueprint("users", __name__, url_prefix="/users")


def save_file(file):
    upload_dir = "static/uploads/users"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)

    filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
    upload_path = os.path.join(upload_dir, filename)
    file.save(upload_path)
    return f"/static/uploads/users/{filename}"

# create route
@users_bp.route("/", methods=["POST"])
def create_user():
    try:
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        role = request.form.get("role", "user")

        if not username or not email or not password:
            return jsonify({"error": "All fields are required"}), 400

        hashed_password = generate_password_hash(password)

        image_url = None
        if "image" in request.files:
            file = request.files["image"]
            image_url = save_file(file)

        user_id = str(uuid.uuid4())
        user_data = {
            "id": user_id,
            "name": username,
            "email": email,
            "password": hashed_password,
            "role": role,
            "image_url": image_url,
            "created_at": datetime.utcnow(),
        }

        db.collection("users").document(user_id).set(user_data)

        return jsonify({"message": "User created successfully", "user": user_data}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# index route
@users_bp.route("/", methods=["GET"])
def get_users():
    users_ref = db.collection("users").stream()
    users = [u.to_dict() for u in users_ref]
    return jsonify(users), 200

# byid route
@users_bp.route("/<user_id>", methods=["GET"])
def get_user(user_id):
    try:
        doc_ref = db.collection("users").document(user_id)
        doc = doc_ref.get()

        if not doc.exists:
            return jsonify({"error": "User not found"}), 404

        user = doc.to_dict()
        user["id"] = doc.id

        return jsonify(user), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# update byid route
@users_bp.route("/<user_id>", methods=["PUT"])
def update_user(user_id):
    name = request.form.get("name")
    email = request.form.get("email")
    password = request.form.get("password")
    role = request.form.get("role")

    update_data = {}

    if name:
        update_data["name"] = name

    if email:
        update_data["email"] = email

    if password and password.strip() != "":
        update_data["password"] = generate_password_hash(password)

    if role:
        update_data["role"] = role

    if "image" in request.files:
        image = request.files["image"]
        if image.filename != "":
            filename = secure_filename(image.filename)
            save_path = os.path.join("static/uploads/users", filename)
            image.save(save_path)
            update_data["image_url"] = f"/static/uploads/users/{filename}"

    db.collection("users").document(user_id).update(update_data)

    return jsonify({"message": "User updated successfully"}), 200

# delete byid route
@users_bp.route("/<user_id>", methods=["DELETE"])
def delete_user(user_id):
    db.collection("users").document(user_id).delete()
    return jsonify({"message": "User deleted successfully"}), 200

# userlogin route


@users_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400

    users_ref = db.collection("users").where("email", "==", email).stream()
    user = None
    for u in users_ref:
        user = u.to_dict()
        user["id"] = u.id
        break

    if not user:
        return jsonify({"error": "User not found"}), 404

    if not check_password_hash(user["password"], password):
        return jsonify({"error": "Invalid credentials"}), 401

    role_id = user.get("role")
    role_data = {}

    if role_id:
        role_doc = db.collection("roles").document(role_id).get()
        if role_doc.exists:
            role_data = role_doc.to_dict()

    permissions_details = []
    for perm_id in role_data.get("permissions", []):
        perm_doc = db.collection("permissions").document(perm_id).get()
        if perm_doc.exists:
            perm_data = perm_doc.to_dict()
            perm_data["id"] = perm_doc.id
            permissions_details.append(perm_data)

    token = generate_token(email)

    return (
        jsonify(
            {
                "message": "Login successful",
                "token": token,
                "user": {
                    "id": user["id"],
                    "email": user["email"],
                    "name": user.get("name", ""),
                    "role_name": role_data.get("role_name", ""),
                    "permissions": permissions_details,
                    "user_img": user["image_url"],
                },
            }
        ),
        200,
    )


@users_bp.route("/me", methods=["GET"])
def get_current_user():
    email = request.headers.get("X-User-Email")

    if not email:
        return jsonify({"error": "Email header missing"}), 400

    users_ref = db.collection("users").where("email", "==", email).stream()

    user = None
    for u in users_ref:
        user = u.to_dict()
        user["id"] = u.id
        break

    if not user:
        return jsonify({"error": "User not found"}), 404

    recent_activity = [
        {"icon": "ri-login-box-line", "color": "success", "message": "Logged into the system", "time": "5 mins ago"},
        {"icon": "ri-pencil-line", "color": "warning", "message": "Updated profile settings", "time": "1 hour ago"},
    ]

    performance = {"lectures": 10, "meetings": 5, "students": 50}

    return jsonify({
        "id": user["id"],
        "name": user.get("name", ""),
        "email": user.get("email", ""),
        "phone": user.get("phone", ""),
        "role": user.get("role_name", user.get("role", "User")),
        "joined": user.get("created_at").strftime("%B %Y") if user.get("created_at") else "",
        "status": "Active",
        "image_url": user.get("image_url", ""),
        "recentActivity": recent_activity,
        "performance": performance,
    }), 200
