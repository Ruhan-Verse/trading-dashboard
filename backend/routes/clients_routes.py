from flask import Blueprint, jsonify
from sqlalchemy import func
from models.database import SessionLocal
from models.models import Client, Upload, Trade

clients_bp = Blueprint("clients", __name__)


@clients_bp.route("/clients", methods=["GET"])
def get_clients():
    db = SessionLocal()
    try:
        # Single query: left join trade counts and upload counts
        trade_counts = (
            db.query(Trade.client_id, func.count(Trade.id).label("cnt"))
            .group_by(Trade.client_id)
            .subquery()
        )
        upload_counts = (
            db.query(Upload.client_id, func.count(Upload.id).label("cnt"))
            .group_by(Upload.client_id)
            .subquery()
        )

        rows = (
            db.query(
                Client,
                func.coalesce(trade_counts.c.cnt, 0).label("trade_count"),
                func.coalesce(upload_counts.c.cnt, 0).label("upload_count"),
            )
            .outerjoin(trade_counts, Client.id == trade_counts.c.client_id)
            .outerjoin(upload_counts, Client.id == upload_counts.c.client_id)
            .order_by(Client.client_name)
            .all()
        )

        result = [
            {
                "id": c.id,
                "client_name": c.client_name,
                "created_at": c.created_at.isoformat() if c.created_at else "",
                "trade_count": trade_count,
                "upload_count": upload_count,
            }
            for c, trade_count, upload_count in rows
        ]
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        db.close()


@clients_bp.route("/client/<int:client_id>", methods=["GET"])
def get_client(client_id):
    db = SessionLocal()
    try:
        client = db.query(Client).filter(Client.id == client_id).first()
        if not client:
            return jsonify({"error": "Client not found"}), 404

        uploads = db.query(Upload).filter(Upload.client_id == client_id).order_by(Upload.upload_time.desc()).all()
        upload_list = [{
            "id": u.id,
            "filename": u.original_filename,
            "upload_time": u.upload_time.isoformat() if u.upload_time else "",
            "total_rows": u.total_rows,
            "inserted_rows": u.inserted_rows,
            "duplicate_rows": u.duplicate_rows,
            "failed_rows": u.failed_rows,
        } for u in uploads]

        return jsonify({
            "id": client.id,
            "client_name": client.client_name,
            "created_at": client.created_at.isoformat() if client.created_at else "",
            "uploads": upload_list,
        })
    finally:
        db.close()