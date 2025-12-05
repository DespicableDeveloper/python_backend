from flask import Blueprint, request, jsonify
from firebase import db
import uuid
from datetime import datetime

meetings_bp = Blueprint("meetings", __name__, url_prefix="/meetings")


# Create Meeting
@meetings_bp.route("/", methods=["POST"])
def create_meeting():
    try:
        data = request.get_json()
        topic = data.get("topic")
        date = data.get("date")
        start_time = data.get("startTime")
        end_time = data.get("endTime")
        class_id = data.get("classId")
        teacher_id = data.get("teacherId")

        if (
            not topic
            or not date
            or not start_time
            or not end_time
            or not class_id
            or not teacher_id
        ):
            return jsonify({"error": "All fields are required"}), 400

        meeting_id = str(uuid.uuid4())
        meeting_link = f"{uuid.uuid4().hex}"

        meeting_data = {
            "id": meeting_id,
            "topic": topic,
            "date": date,
            "startTime": start_time,
            "endTime": end_time,
            "classId": class_id,
            "teacherId": teacher_id,
            "meeting_link": meeting_link,
            "createdAt": datetime.utcnow().isoformat(),
        }

        db.collection("meetings").document(meeting_id).set(meeting_data)

        return (
            jsonify(
                {
                    "message": "Meeting created successfully",
                    "meeting_link": meeting_link,
                    "meeting": meeting_data,
                }
            ),
            201,
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@meetings_bp.route("/", methods=["GET"])
def get_meetings():
    try:
        meetings_ref = db.collection("meetings").stream()
        meetings = [m.to_dict() for m in meetings_ref]
        return jsonify(meetings), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@meetings_bp.route("/class/<class_id>", methods=["GET"])
def get_meetings_by_class(class_id):
    try:
        meetings_ref = (
            db.collection("meetings").where("classId", "==", class_id).stream()
        )
        meetings = [m.to_dict() for m in meetings_ref]
        return jsonify(meetings), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@meetings_bp.route("/<id>", methods=["GET"])
def get_meeting_by_id(id):
    try:
        doc = db.collection("meetings").document(id).get()
        if not doc.exists:
            return jsonify({"error": "Meeting not found"}), 404
        return jsonify(doc.to_dict()), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@meetings_bp.route("/<id>", methods=["PUT"])
def update_meeting(id):
    try:
        data = request.get_json()
        doc_ref = db.collection("meetings").document(id)
        doc = doc_ref.get()

        if not doc.exists:
            return jsonify({"error": "Meeting not found"}), 404

        update_data = {}
        for field in ["topic", "date", "startTime", "endTime", "classId", "teacherId"]:
            if data.get(field):
                update_data[field] = data.get(field)
        update_data["updatedAt"] = datetime.utcnow().isoformat()

        doc_ref.update(update_data)
        return jsonify({"message": "Meeting updated successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@meetings_bp.route("/<id>", methods=["DELETE"])
def delete_meeting(id):
    try:
        doc_ref = db.collection("meetings").document(id)
        doc = doc_ref.get()

        if not doc.exists:
            return jsonify({"error": "Meeting not found"}), 404

        doc_ref.delete()
        return jsonify({"message": "Meeting deleted successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@meetings_bp.route("/attend/<meeting_link>", methods=["GET"])
def get_meeting_by_link(meeting_link):
    try:
        meetings_ref = (
            db.collection("meetings").where("meeting_link", "==", meeting_link).stream()
        )
        meetings = [m.to_dict() for m in meetings_ref]

        if not meetings:
            return jsonify({"error": "Meeting not found"}), 404

        return jsonify(meetings[0]), 200 
    except Exception as e:
        return jsonify({"error": str(e)}), 500
