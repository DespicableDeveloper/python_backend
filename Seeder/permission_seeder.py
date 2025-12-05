import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from firebase import db, create_permission


def delete_all_permissions():
    permissions_ref = db.collection("permissions")
    docs = permissions_ref.stream()

    deleted = 0
    for doc in docs:
        doc.reference.delete()
        deleted += 1

    print(f" Deleted {deleted} old permissions")


permissions = [
    "view_role",
    "add_role",
    "edit_role",
    "delete_role",
    
    "view_user",
    "add_user",
    "edit_user",
    "delete_user",
    
    "view_student",
    "add_student",
    "edit_student",
    "delete_student",
    
    "view_teacher",
    "add_teacher",
    "edit_teacher",
    "delete_teacher",
    
    "view_class",
    "add_class",
    "edit_class",
    "delete_class",
    
    "view_lecture",
    "add_lecture",
    "edit_lecture",
    "delete_lecture",
    
    "view_meeting",
    "add_meeting",
    "edit_meeting",
    "delete_meeting",
]


def seed_permissions():
    print("Seeding permissions...")

    delete_all_permissions()

    for perm in permissions:
        result = create_permission(perm)
        print(f"[+] Added: {result}")

    print("\n[✔] Permissions re-seeded successfully!")


if __name__ == "__main__":
    seed_permissions()
