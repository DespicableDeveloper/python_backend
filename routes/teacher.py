from flask import Blueprint, request, jsonify
from firebase import db
from datetime import datetime
import uuid

teachers_bp = Blueprint("teachers", __name__, url_prefix="/teachers")


# create route
@teachers_bp.route("/", methods=["POST", "OPTIONS"])
def create_teacher():
    if request.method == "OPTIONS":
        return jsonify({"status": "OK"}), 200

    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    user_id = data.get("userId")
    fullName = data.get("fullName")
    email = data.get("email")
    subject = data.get("subject")
    contact = data.get("contact")

    if not user_id:
        return jsonify({"error": "userId is required"}), 400

    teacher_id = str(uuid.uuid4())

    teacher_data = {
        "id": teacher_id,
        "user_id": user_id,
        "fullName": fullName,
        "email": email,
        "subject": subject,
        "contact": contact,
        "created_at": datetime.utcnow().isoformat(),
    }

    db.collection("teachers").document(teacher_id).set(teacher_data)

    return jsonify({"message": "Teacher created", "id": teacher_id}), 201


# index route
@teachers_bp.route("/", methods=["GET"])
def get_teachers():
    docs = db.collection("teachers").stream()
    teachers = [d.to_dict() for d in docs]
    return jsonify(teachers), 200


# byid route
@teachers_bp.route("/<teacher_id>", methods=["GET"])
def get_teacher(teacher_id):
    doc = db.collection("teachers").document(teacher_id).get()
    if not doc.exists:
        return jsonify({"error": "Not found"}), 404
    return jsonify(doc.to_dict()), 200


# update byid route
@teachers_bp.route("/<teacher_id>", methods=["PUT", "OPTIONS"])
def update_teacher(teacher_id):
    if request.method == "OPTIONS":
        return jsonify({"ok": True}), 200

    data = request.get_json()

    update_data = {}

    for field in ["fullName", "email", "subject", "contact", "user_id"]:
        if field in data:
            update_data[field] = data[field]

    db.collection("teachers").document(teacher_id).update(update_data)

    return jsonify({"message": "Updated"}), 200


# delete byid route
@teachers_bp.route("/<teacher_id>", methods=["DELETE", "OPTIONS"])
def delete_teacher(teacher_id):
    if request.method == "OPTIONS":
        return jsonify({"ok": True}), 200

    db.collection("teachers").document(teacher_id).delete()
    return jsonify({"message": "Deleted"}), 200
