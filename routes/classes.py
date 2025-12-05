from flask import Blueprint, request, jsonify
from firebase import db
import uuid
from datetime import datetime

class_bp = Blueprint("classes", __name__, url_prefix="/classes")


# create route
@class_bp.route("/", methods=["POST"])
def create_class():
    try:
        data = request.get_json()

        class_id = str(uuid.uuid4())

        payload = {
            "id": class_id,
            "className": data.get("className"),
            "teacherId": data.get("teacherId"),
            "createdAt": datetime.utcnow().isoformat(),
        }

        db.collection("classes").document(class_id).set(payload)

        return jsonify({"message": "Class created", "id": class_id}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# index route
@class_bp.route("/", methods=["GET"])
def get_classes():
    try:
        docs = db.collection("classes").stream()

        classes = []
        for d in docs:
            item = d.to_dict()
            item["id"] = d.id
            classes.append(item)

        return jsonify(classes), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# byid route
@class_bp.route("/<id>", methods=["GET"])
def get_class(id):
    try:
        doc = db.collection("classes").document(id).get()

        if not doc.exists:
            return jsonify({"error": "Class not found"}), 404

        data = doc.to_dict()
        return jsonify(data), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# update byid route
@class_bp.route("/<id>", methods=["PUT"])
def update_class(id):
    try:
        data = request.get_json()

        update_data = {
            "className": data.get("className"),
            "teacherId": data.get("teacherId"),
            "updatedAt": datetime.utcnow().isoformat(),
        }

        db.collection("classes").document(id).update(update_data)

        return jsonify({"message": "Class updated"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# delete byid route
@class_bp.route("/<id>", methods=["DELETE"])
def delete_class(id):
    try:

        db.collection("classes").document(id).delete()

        return jsonify({"message": "Class deleted"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
