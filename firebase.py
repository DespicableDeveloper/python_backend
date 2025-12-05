import firebase_admin
from firebase_admin import credentials, firestore, storage
from datetime import datetime
import os

db = None
bucket = None



def initialize_firebase():
    """Initialize Firebase and create global db + storage references"""
    global db, bucket

    if not firebase_admin._apps: 
        base_dir = os.path.dirname(os.path.abspath(__file__))
        cred_path = os.path.join(base_dir, "serviceAccountKey.json")

        cred = credentials.Certificate(cred_path)
        firebase_admin.initialize_app(
            cred, {"storageBucket": "education-iu-db.appspot.com"}
        )
        print("🔥 Firebase connected successfully!")

    db = firestore.client()
    bucket = storage.bucket()


initialize_firebase()


def create_permission(permission_name, description=""):
    try:
        data = {
            "permission_name": permission_name,
            "created_at": datetime.utcnow(),
        }
        db.collection("permissions").add(data)
        return {"message": "Permission created successfully "}
    except Exception as e:
        return {"error": str(e)}


def create_role(role_name, permission_ids):
    """Add a new role with references to permissions"""
    try:
        data = {
            "role_name": role_name,
            "permissions": permission_ids,
            "created_at": datetime.utcnow(),
        }
        db.collection("roles").add(data)
        return {"message": "Role created successfully "}
    except Exception as e:
        return {"error": str(e)}


def get_roles():
    """Fetch all roles with permission names"""
    try:
        roles_ref = db.collection("roles").stream()
        roles = []

        for r in roles_ref:
            role_data = r.to_dict()
            role_data["id"] = r.id

          
            perms = []
            for perm_id in role_data.get("permissions", []):
                perm_doc = db.collection("permissions").document(perm_id).get()
                if perm_doc.exists:
                    perms.append(perm_doc.to_dict()["permission_name"])
            role_data["permissions"] = perms
            roles.append(role_data)

        return roles
    except Exception as e:
        return {"error": str(e)}


def create_user(username, email, password, role, image_url=None):
    """Add new user"""
    try:
        data = {
            "username": username,
            "email": email,
            "password": password,
            "role": role,
            "image_url": image_url,
            "created_at": datetime.utcnow(),
        }
        db.collection("users").add(data)
        return {"message": "User created successfully "}
    except Exception as e:
        return {"error": str(e)}


def create_class(class_name, teacher_name):
    """Add new class"""
    try:
        data = {
            "class_name": class_name,
            "teacher_name": teacher_name,
            "created_at": datetime.utcnow(),
        }
        db.collection("classes").add(data)
        return {"message": "Class created successfully "}
    except Exception as e:
        return {"error": str(e)}


def upload_lecture(title, description, file_path, teacher_name):
    """Upload lecture file to Firebase Storage"""
    try:
        blob = bucket.blob(f"lectures/{title}_{int(datetime.now().timestamp())}")
        blob.upload_from_filename(file_path)
        file_url = blob.public_url

        data = {
            "title": title,
            "description": description,
            "file_url": file_url,
            "teacher_name": teacher_name,
            "uploaded_at": datetime.utcnow(),
        }
        db.collection("lectures").add(data)
        return {"message": "Lecture uploaded successfully ", "file_url": file_url}
    except Exception as e:
        return {"error": str(e)}


def create_meeting(topic, date, time, meeting_link, created_by):
    """Schedule new meeting"""
    try:
        data = {
            "topic": topic,
            "date": date,
            "time": time,
            "meeting_link": meeting_link,
            "created_by": created_by,
            "status": "upcoming",
            "created_at": datetime.utcnow(),
        }
        db.collection("meetings").add(data)
        return {"message": "Meeting scheduled successfully "}
    except Exception as e:
        return {"error": str(e)}


def create_student(name, email, roll_no, class_name, image_url=None):
    """Add new student"""
    try:
        data = {
            "name": name,
            "email": email,
            "roll_no": roll_no,
            "class_name": class_name,
            "image_url": image_url,
            "created_at": datetime.utcnow(),
        }
        db.collection("students").add(data)
        return {"message": "Student created successfully "}
    except Exception as e:
        return {"error": str(e)}


def create_teacher(name, email, subject, contact, image_url=None):
    """Add new teacher"""
    try:
        data = {
            "name": name,
            "email": email,
            "subject": subject,
            "contact": contact,
            "image_url": image_url,
            "created_at": datetime.utcnow(),
        }
        db.collection("teachers").add(data)
        return {"message": "Teacher created successfully "}
    except Exception as e:
        return {"error": str(e)}
