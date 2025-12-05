from flask import Blueprint, request, jsonify
from firebase import db
import uuid, os
from datetime import datetime
from werkzeug.utils import secure_filename
from moviepy import VideoFileClip, AudioFileClip
import noisereduce as nr
import numpy as np
from scipy.io import wavfile
import tempfile

lecture_bp = Blueprint("lectures", __name__, url_prefix="/lectures")

UPLOAD_FOLDER = "static/uploads/lectures"
ALLOWED_EXT = {"mp4"}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_video(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT

def reduce_noise_in_video(video_path):
    clip = VideoFileClip(video_path)
    audio_path = tempfile.mktemp(suffix=".wav")
    
    clip.audio.write_audiofile(audio_path)
    rate, data = wavfile.read(audio_path)
    if data.ndim > 1:
        data = data[:,0]
    reduced_noise = nr.reduce_noise(y=data.astype(np.float32), sr=rate)
    
    clean_audio_path = tempfile.mktemp(suffix=".wav")
    wavfile.write(clean_audio_path, rate, reduced_noise.astype(np.int16))

    new_audio = AudioFileClip(clean_audio_path)
    final_clip = clip.set_audio(new_audio)
    final_clip.write_videofile(video_path, codec="libx264", audio_codec="aac")

    os.remove(audio_path)
    os.remove(clean_audio_path)


@lecture_bp.route("/", methods=["POST"])
def create_lecture():
    try:
        title = request.form.get("title")
        description = request.form.get("description")
        teacherId = request.form.get("teacherId")
        classId = request.form.get("classId")  # <-- new
        file = request.files.get("file")

        if not file:
            return jsonify({"error": "Video file is required!"}), 400
        if not allowed_video(file.filename):
            return jsonify({"error": "Only MP4 allowed!"}), 400

        lecture_id = str(uuid.uuid4())
        filename = secure_filename(f"{lecture_id}.mp4")
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        reduce_noise_in_video(filepath)

        payload = {
            "id": lecture_id,
            "title": title,
            "description": description,
            "videoPath": filepath,
            "teacherId": teacherId,
            "classId": classId, 
            "createdAt": datetime.utcnow().isoformat()
        }

        db.collection("lectures").document(lecture_id).set(payload)
        return jsonify({"message": "Lecture created successfully!", "id": lecture_id}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@lecture_bp.route("/", methods=["GET"])
def get_lectures():
    try:
        docs = db.collection("lectures").stream()
        result = [doc.to_dict() for doc in docs]
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@lecture_bp.route("/<id>", methods=["GET"])
def get_lecture(id):
    try:
        doc = db.collection("lectures").document(id).get()
        if not doc.exists:
            return jsonify({"error": "Lecture not found"}), 404
        return jsonify(doc.to_dict()), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@lecture_bp.route("/<id>", methods=["PUT"])
def update_lecture(id):
    try:
        data = request.form
        file = request.files.get("file")

        update_data = {
            "title": data.get("title"),
            "description": data.get("description"),
            "teacherId": data.get("teacherId"),
            "classId": data.get("classId"), 
            "updatedAt": datetime.utcnow().isoformat()
        }

        if file:
            if not allowed_video(file.filename):
                return jsonify({"error": "Only MP4 allowed!"}), 400
            filename = secure_filename(f"{id}.mp4")
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)

            reduce_noise_in_video(filepath)
            update_data["videoPath"] = filepath

        db.collection("lectures").document(id).update(update_data)
        return jsonify({"message": "Lecture updated successfully!"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@lecture_bp.route("/<id>", methods=["DELETE"])
def delete_lecture(id):
    try:
        doc_ref = db.collection("lectures").document(id)
        doc = doc_ref.get()
        if not doc.exists:
            return jsonify({"error": "Lecture not found"}), 404

        data = doc.to_dict()
        video_path = data.get("videoPath")
        if video_path and os.path.exists(video_path):
            os.remove(video_path)

        doc_ref.delete()
        return jsonify({"message": "Lecture deleted successfully!"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
