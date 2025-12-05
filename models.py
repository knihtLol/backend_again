from datetime import datetime
from bson import ObjectId

# ----------------------------------------
# MongoDB Document Helper Models (NOT ORM)
# ----------------------------------------

class User:
    collection = None   # will be set from app.db.users

    @staticmethod
    def to_dict(doc):
        if not doc:
            return None

        return {
            "id": str(doc["_id"]),
            "name": doc.get("name"),
            "email": doc.get("email"),
            "role": doc.get("role"),
            "building": doc.get("building"),
            "created_at": doc.get("created_at").isoformat() if doc.get("created_at") else None,
        }


class Machine:
    collection = None   # set from app.db.machines

    @staticmethod
    def to_dict(doc):
        if not doc:
            return None

        return {
            "id": str(doc["_id"]),
            "label": doc.get("label"),
            "building": doc.get("building"),
            "type": doc.get("machine_type"),
            "status": doc.get("status"),
        }


class Booking:
    collection = None   # set from app.db.bookings

    @staticmethod
    def to_dict(doc, machine=None, user=None):
        """
        doc     = booking document
        machine = machine document (optional)
        user    = user document (optional)
        """

        return {
            "id": str(doc["_id"]),
            "user_id": doc.get("user_id"),
            "building": machine.get("building") if machine else "N/A",
            "machine_label": machine.get("label") if machine else "N/A",
            "pickup_date": doc.get("pickup_date"),
            "time_slot": doc.get("time_slot"),
            "status": doc.get("status"),
            "notes": doc.get("notes"),
            "created_at": doc.get("created_at").isoformat() if doc.get("created_at") else None,
            "user": User.to_dict(user) if user else None,
        }
