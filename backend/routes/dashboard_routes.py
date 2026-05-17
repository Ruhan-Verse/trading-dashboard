from flask import Blueprint, jsonify
from sqlalchemy import func
from models.database import SessionLocal
from models.models import Client, Upload, Trade

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard", methods=["GET"])
def get_dashboard():
    db = SessionLocal()
    try:
        total_clients = db.query(func.count(Client.id)).scalar()
        total_uploads = db.query(func.count(Upload.id)).scalar()
        total_orders = db.query(func.count(Trade.id)).scalar()

        status_counts = (
            db.query(Trade.order_status, func.count(Trade.id))
            .group_by(Trade.order_status)
            .all()
        )
        status_map = {s: c for s, c in status_counts}

        return jsonify({
            "total_clients": total_clients,
            "total_uploads": total_uploads,
            "total_orders": total_orders,
            "executed_orders": status_map.get("Fully Executed", 0),
            "rejected_orders": status_map.get("Rejected", 0),
            "cancelled_orders": status_map.get("Cancelled", 0),
            "pending_orders": status_map.get("Pending", 0),
            "status_breakdown": status_map,
        })
    finally:
        db.close()
