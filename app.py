from datetime import datetime
from bson import ObjectId
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient
from models import User, Machine, Booking

# -------------------------
#  Flask App + MongoDB init
# -------------------------

def create_app():
    app = Flask(__name__)

    # ⚠️ Change to your MongoDB URI
    MONGO_URI = "mongodb://localhost:27017/"
    client = MongoClient(MONGO_URI)

    app.db = client["wash_e"]   # database name

    CORS(app, supports_credentials=True)

    return app


app = create_app()

User.collection = app.db.users
Machine.collection = app.db.machines
Booking.collection = app.db.bookings


# Helpers ----------------------------------

def to_json(doc):
    """Convert MongoDB document to JSON-serializable dict"""
    if not doc:
        return doc

    doc["_id"] = str(doc["_id"])
    return doc


# -----------------------------
#        Authentication
# -----------------------------

@app.route("/api/register", methods=["POST"])
def register():
    try:
        data = request.get_json() or {}

        if not all(k in data for k in ("email", "password", "building")):
            return jsonify({"error": "Missing required fields"}), 400

        users = app.db.users

        if users.find_one({"email": data["email"]}):
            return jsonify({"error": "Email already registered"}), 400

        user = {
            "name": data.get("name", "User"),
            "email": data["email"],
            "building": data["building"],
            "role": "USER",
            "password_hash": generate_password_hash(data["password"]),
            "created_at": datetime.utcnow(),
        }

        users.insert_one(user)

        return jsonify({"message": "User registered successfully", "user": to_json(user)}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/auth/login", methods=["POST"])
def login():
    try:
        data = request.get_json() or {}

        if not all(k in data for k in ("email", "password")):
            return jsonify({"error": "Email and password required"}), 400

        user = app.db.users.find_one({"email": data["email"]})

        if not user or not check_password_hash(user["password_hash"], data["password"]):
            return jsonify({"error": "Invalid credentials"}), 401

        return jsonify({"message": "Login successful", "user": to_json(user)})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
#      User Bookings
# -----------------------------

@app.route("/api/bookings", methods=["GET"])
def get_user_bookings():
    try:
        user_id = request.args.get("user_id")
        if not user_id:
            return jsonify({"error": "User ID required"}), 400

        bookings = list(app.db.bookings.find({"user_id": user_id}))
        return jsonify([to_json(b) for b in bookings])

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/bookings", methods=["POST"])
def create_booking():
    try:
        data = request.get_json() or {}
        required = ["user_id", "machine_id", "pickup_date", "time_slot"]

        if not all(k in data for k in required):
            return jsonify({"error": "Missing fields"}), 400

        machines = app.db.machines
        bookings = app.db.bookings

        machine = machines.find_one({"_id": ObjectId(data["machine_id"])})

        if not machine:
            return jsonify({"error": "Machine not found"}), 404

        if machine.get("status") != "AVAILABLE":
            return jsonify({"error": "Machine not available"}), 400

        booking = {
            "user_id": data["user_id"],
            "machine_id": data["machine_id"],
            "pickup_date": data["pickup_date"],
            "time_slot": data["time_slot"],
            "notes": data.get("notes", ""),
            "status": "PENDING",
            "created_at": datetime.utcnow(),
        }

        bookings.insert_one(booking)

        return jsonify({"message": "Booking created", "booking": to_json(booking)}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
#      Admin Bookings
# -----------------------------

@app.route("/api/admin/bookings", methods=["GET"])
def get_all_bookings():
    try:
        status_filter = request.args.get("status")
        building_filter = request.args.get("building")

        query = {}

        if status_filter and status_filter != "All Status":
            query["status"] = status_filter.upper()

        if building_filter and building_filter != "All Buildings":
            # Join Machines → Match building → Filter Booking
            machine_ids = [
                str(m["_id"]) for m in app.db.machines.find({"building": building_filter})
            ]
            query["machine_id"] = {"$in": machine_ids}

        bookings = list(app.db.bookings.find(query))

        return jsonify([to_json(b) for b in bookings])

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/admin/bookings/<string:booking_id>", methods=["PATCH"])
def update_booking_status(booking_id):
    try:
        data = request.get_json() or {}

        result = app.db.bookings.update_one(
            {"_id": ObjectId(booking_id)},
            {"$set": {"status": data.get("status")}}
        )

        if result.matched_count == 0:
            return jsonify({"error": "Booking not found"}), 404

        booking = app.db.bookings.find_one({"_id": ObjectId(booking_id)})

        return jsonify({"message": "Updated", "booking": to_json(booking)})

    except Exception:
        return jsonify({"error": "Invalid booking ID"}), 400


# -----------------------------
#         Machines
# -----------------------------

@app.route("/api/machines", methods=["GET"])
def get_machines():
    try:
        building = request.args.get("building")

        query = {}
        if building:
            query["building"] = building

        machines = list(app.db.machines.find(query))

        return jsonify([to_json(m) for m in machines])

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
#          Stats
# -----------------------------

@app.route("/api/admin/stats", methods=["GET"])
def get_stats():
    try:
        b = app.db.bookings

        total = b.count_documents({})
        pending = b.count_documents({"status": "PENDING"})
        in_progress = b.count_documents({"status": "IN_PROGRESS"})
        completed = b.count_documents({"status": "COMPLETED"})

        return jsonify({
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "completed": completed
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
#          Buildings
# -----------------------------

@app.route("/api/buildings", methods=["GET"])
def get_buildings():
    try:
        buildings = app.db.machines.distinct("building")
        return jsonify(buildings)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5000)
