from flask import Blueprint, request, jsonify
from firebase import db
from datetime import datetime
import uuid

students_bp = Blueprint("students", __name__, url_prefix="/students")

@students_bp.route("/users", methods=["GET"])
def get_student_users():
    docs = db.collection("users").where("role", "==", "student").stream()
    users = [
        {"id": d.id, "name": d.to_dict().get("name"), "email": d.to_dict().get("email")}
        for d in docs
    ]
    return jsonify(users), 200

@students_bp.route("/classes", methods=["GET"])
def get_classes():
    docs = db.collection("classes").stream()
    classes = [{"id": d.id, "name": d.to_dict().get("name")} for d in docs]
    return jsonify(classes), 200

@students_bp.route("/", methods=["POST", "OPTIONS"])
def create_student():
    if request.method == "OPTIONS":
        return jsonify({"status": "OK"}), 200

    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    user_id = data.get("userId")
    class_id = data.get("classId")
    education_level = data.get("educationLevel")
    dob = data.get("dob")
    cnic = data.get("cnic")
    parent_contact = data.get("parentContact")
    remarks = data.get("remarks")

    if not user_id or not class_id or not education_level or not dob or not cnic:
        return jsonify({"error": "Missing required fields"}), 400

    student_id = str(uuid.uuid4())
    student_data = {
        "id": student_id,
        "user_id": user_id,
        "class_id": class_id,
        "education_level": education_level,
        "dob": dob,
        "cnic": cnic,
        "parent_contact": parent_contact,
        "remarks": remarks,
        "created_at": datetime.utcnow().isoformat()
    }

    db.collection("students").document(student_id).set(student_data)
    return jsonify({"message": "Student created", "id": student_id}), 201

@students_bp.route("/", methods=["GET"])
def get_students():
    docs = db.collection("students").stream()
    students = [d.to_dict() for d in docs]
    return jsonify(students), 200

@students_bp.route("/<student_id>", methods=["GET"])
def get_student(student_id):
    doc = db.collection("students").document(student_id).get()
    if not doc.exists:
        return jsonify({"error": "Not found"}), 404
    return jsonify(doc.to_dict()), 200

@students_bp.route("/<student_id>", methods=["PUT", "OPTIONS"])
def update_student(student_id):
    if request.method == "OPTIONS":
        return jsonify({"ok": True}), 200

    data = request.get_json()
    update_data = {}

    mapping = {
        "userId": "user_id",
        "classId": "class_id",
        "educationLevel": "education_level",
        "dob": "dob",
        "cnic": "cnic",
        "parentContact": "parent_contact",
        "remarks": "remarks"
    }

    for key, db_field in mapping.items():
        if key in data:
            update_data[db_field] = data[key]

    if update_data:
        db.collection("students").document(student_id).update(update_data)

    return jsonify({"message": "Updated"}), 200


@students_bp.route("/<student_id>", methods=["DELETE", "OPTIONS"])
def delete_student(student_id):
    if request.method == "OPTIONS":
        return jsonify({"ok": True}), 200

    db.collection("students").document(student_id).delete()
    return jsonify({"message": "Deleted"}), 200
