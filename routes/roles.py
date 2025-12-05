from flask import Blueprint, request, jsonify
from firebase import db
from datetime import datetime
from utils.auth_utils import verify_token

roles_bp = Blueprint("roles", __name__, url_prefix="/roles")

# create route
@roles_bp.route("/", methods=["POST"])
def create_role():
    decoded = verify_token()
    if isinstance(decoded, tuple):
        return decoded

    try:
        data = request.get_json()
        role_name = data.get("role_name")
        permission_ids = data.get("permissions", [])

        if not role_name:
            return jsonify({"error": "Role name is required"}), 400

        new_role = {
            "role_name": role_name,
            "permissions": permission_ids,
            "created_at": datetime.utcnow(),
            "created_by": decoded["email"],
        }

        db.collection("roles").add(new_role)
        return jsonify({"message": "Role added successfully "}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# index route
@roles_bp.route("/", methods=["GET"])
def get_roles():
    decoded = verify_token()
    if isinstance(decoded, tuple):
        return decoded

    try:
        roles_ref = db.collection("roles").stream()
        roles = []

        for role in roles_ref:
            r = role.to_dict()
            r["id"] = role.id

            perm_names = []
            for pid in r.get("permissions", []):
                perm_doc = db.collection("permissions").document(pid).get()
                if perm_doc.exists:
                    perm_names.append(perm_doc.to_dict()["permission_name"])
            r["permissions"] = perm_names
            roles.append(r)

        return jsonify(roles), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# byid route
@roles_bp.route("/<id>", methods=["GET"])
def get_role(id):
    decoded = verify_token()
    if isinstance(decoded, tuple):
        return decoded

    try:
        role_doc = db.collection("roles").document(id).get()
        if not role_doc.exists:
            return jsonify({"error": "Role not found"}), 404

        role_data = role_doc.to_dict()
        role_data["id"] = role_doc.id

        perm_names = []
        for pid in role_data.get("permissions", []):
            perm_doc = db.collection("permissions").document(pid).get()
            if perm_doc.exists:
                perm_names.append(perm_doc.to_dict()["permission_name"])
        role_data["permissions"] = role_data.get("permissions", [])
        role_data["permission_names"] = perm_names

        return jsonify(role_data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# update byid route
@roles_bp.route("/<id>", methods=["PUT"])
def update_role(id):
    decoded = verify_token()
    if isinstance(decoded, tuple):
        return decoded

    try:
        data = request.get_json()
        db.collection("roles").document(id).update(data)
        return jsonify({"message": "Role updated successfully "}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# delete byid route
@roles_bp.route("/<id>", methods=["DELETE"])
def delete_role(id):
    decoded = verify_token()
    if isinstance(decoded, tuple):
        return decoded

    try:
        db.collection("roles").document(id).delete()
        return jsonify({"message": "Role deleted successfully "}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


permissions_bp = Blueprint("permissions", __name__, url_prefix="/permissions")


@permissions_bp.route("/", methods=["GET"])
def get_permissions():
    decoded = verify_token()
    if isinstance(decoded, tuple):
        return decoded

    try:
        perms_ref = db.collection("permissions").stream()
        permissions = []
        for perm in perms_ref:
            p = perm.to_dict()
            p["id"] = perm.id
            permissions.append(p)
        return jsonify(permissions), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# saerch byid route
@roles_bp.route("/search", methods=["GET"])
def search_role():
    role_name = request.args.get("name")

    if not role_name:
        return jsonify({"error": "Role name is required"}), 400

    query = db.collection("roles").where("role_name", "==", role_name).stream()

    found_role = None
    for r in query:
        data = r.to_dict()
        data["id"] = r.id  
        found_role = data
        break

    if not found_role:
        return jsonify({"error": "Role not found"}), 404

    return jsonify({"roleId": found_role["id"]}), 200
