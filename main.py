from flask import Flask, jsonify
from flask_cors import CORS
from firebase import initialize_firebase
from routes.roles import roles_bp, permissions_bp
from routes.users import users_bp
from routes.auth import auth_bp
from routes.teacher import teachers_bp
from routes.classes import class_bp
from routes.lectures import lecture_bp
from routes.meetings import meetings_bp
from routes.student import students_bp

app = Flask(__name__)

CORS(
    app,
    resources={r"/api/*": {"origins": "*"}},
    methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

firebase_db = initialize_firebase()
if firebase_db is None:
    print("⚠ DB not initialized properly")

API_PREFIX = "/api"
app.register_blueprint(roles_bp, url_prefix=API_PREFIX + roles_bp.url_prefix)
app.register_blueprint(permissions_bp, url_prefix=API_PREFIX + permissions_bp.url_prefix)
app.register_blueprint(users_bp, url_prefix=API_PREFIX + users_bp.url_prefix)
app.register_blueprint(auth_bp, url_prefix=API_PREFIX + auth_bp.url_prefix)
app.register_blueprint(teachers_bp, url_prefix=API_PREFIX + teachers_bp.url_prefix)
app.register_blueprint(class_bp, url_prefix=API_PREFIX + class_bp.url_prefix)
app.register_blueprint(lecture_bp, url_prefix=API_PREFIX + lecture_bp.url_prefix)
app.register_blueprint(meetings_bp, url_prefix=API_PREFIX + meetings_bp.url_prefix)
app.register_blueprint(students_bp, url_prefix=API_PREFIX + students_bp.url_prefix)

@app.route("/")
def home():
    return jsonify({"message": "Welcome to EduVoice API's!"})

if __name__ == "__main__":
    app.run(debug=True)
