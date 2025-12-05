from werkzeug.security import generate_password_hash
from app import app
from models import User, Machine

with app.app_context():
    users = app.db.users
    machines = app.db.machines

    # ----- ADMIN USER -----
    email = "a.admin@aui.ma"
    password = "administrator"

    admin = users.find_one({"email": email})

    if admin:
        print("✓ Admin already exists")
    else:
        users.insert_one({
            "name": "Administrator",
            "email": email,
            "password_hash": generate_password_hash(password),
            "role": "ADMIN",
            "building": "Building 36",
        })
        print("✓ Admin created successfully")

    # ----- SAMPLE MACHINES -----
    if machines.count_documents({}) == 0:
        sample = [
            {"label": "Washer-36-01", "building": "Building 36", "machine_type": "WASHER", "status": "AVAILABLE"},
            {"label": "Dryer-36-01", "building": "Building 36", "machine_type": "DRYER", "status": "AVAILABLE"},
            {"label": "Washer-39-01", "building": "Building 39", "machine_type": "WASHER", "status": "AVAILABLE"},
            {"label": "Dryer-39-01", "building": "Building 39", "machine_type": "DRYER", "status": "AVAILABLE"},
        ]
        machines.insert_many(sample)
        print("✓ Sample machines added")
    else:
        print("✓ Machines already exist")
