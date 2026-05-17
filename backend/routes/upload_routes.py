import os
import tempfile
from flask import Blueprint, request, jsonify
from models.database import SessionLocal
from services.upload_service import process_upload

upload_bp = Blueprint("upload", __name__)

ALLOWED_EXTENSIONS = {".xls", ".xlsx"}


@upload_bp.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    client_name = (request.form.get("client_name") or "").strip()

    if not client_name:
        return jsonify({"error": "client_name is required"}), 400

    if not file.filename:
        return jsonify({"error": "Empty filename"}), 400

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"error": f"Unsupported file type: {ext}"}), 400

    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        file.save(tmp.name)
        tmp_path = tmp.name

    try:
        db = SessionLocal()
        result = process_upload(db, tmp_path, file.filename, client_name)
        db.close()
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    if "error" in result:
        return jsonify(result), 422

    return jsonify(result), 200
