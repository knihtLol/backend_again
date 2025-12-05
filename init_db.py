from werkzeug.security import generate_password_hash
from app import app
from models import User, Machine

with app.app_context():
    users = app.db.users
    machines = app.db.machines

    print("✓ MongoDB connection OK — no tables needed")

    # ----- Default admin -----
    admin_email = "a.admin@aui.ma"
    admin_password = "administrator"

    admin = users.find_one({"email": admin_email})

    if not admin:
        users.insert_one({
            "name": "Admin User",
            "email": admin_email,
            "password_hash": generate_password_hash(admin_password),
            "role": "ADMIN",
            "building": "Building A",
        })
        print("✓ Default admin created")
    else:
        print("✓ Default admin already exists")

    # ----- Default machines -----
    if machines.count_documents({}) == 0:
        machines.insert_many([
            {"label": "W1", "building": "Building A", "machine_type": "WASHER", "status": "AVAILABLE"},
            {"label": "W2", "building": "Building A", "machine_type": "WASHER", "status": "AVAILABLE"},
            {"label": "D1", "building": "Building A", "machine_type": "DRYER", "status": "AVAILABLE"},
            {"label": "W3", "building": "Building B", "machine_type": "WASHER", "status": "AVAILABLE"},
            {"label": "D2", "building": "Building B", "machine_type": "DRYER", "status": "AVAILABLE"},
        ])
        print("✓ Default machines inserted")
    else:
        print("✓ Machines already exist")
