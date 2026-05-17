import os
import shutil
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from models.models import Client, Upload, Trade
from services.parser import parse_excel, file_hash

UPLOADS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)


def get_or_create_client(db: Session, client_name: str) -> Client:
    client_name = client_name.strip()
    client = db.query(Client).filter(Client.client_name == client_name).first()
    if not client:
        client = Client(client_name=client_name)
        db.add(client)
        db.commit()
        db.refresh(client)
    return client


def process_upload(db: Session, tmp_path: str, original_filename: str, client_name: str) -> dict:
    """
    Save file, parse it, insert trades. Returns summary dict.
    """
    client = get_or_create_client(db, client_name)

    # Save file with timestamp prefix to avoid clashes
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    safe_name = f"{ts}_{client.id}_{original_filename}"
    dest_path = os.path.join(UPLOADS_DIR, safe_name)
    shutil.copy2(tmp_path, dest_path)

    # Parse
    try:
        rows = parse_excel(dest_path)
    except ValueError as e:
        os.remove(dest_path)
        return {"error": str(e)}

    total_rows = len(rows)
    inserted = 0
    duplicates = 0
    failed = 0

    for row in rows:
        if not row.get("sk_order_id"):
            failed += 1
            continue
        try:
            trade = Trade(client_id=client.id, **row)
            db.add(trade)
            db.flush()
            inserted += 1
        except IntegrityError:
            db.rollback()
            duplicates += 1
        except Exception:
            db.rollback()
            failed += 1

    db.commit()

    upload = Upload(
        client_id=client.id,
        filename=safe_name,
        original_filename=original_filename,
        total_rows=total_rows,
        inserted_rows=inserted,
        duplicate_rows=duplicates,
        failed_rows=failed,
    )
    db.add(upload)
    db.commit()

    return {
        "client": client.client_name,
        "client_id": client.id,
        "filename": original_filename,
        "total_rows": total_rows,
        "inserted_rows": inserted,
        "duplicate_rows": duplicates,
        "failed_rows": failed,
    }
