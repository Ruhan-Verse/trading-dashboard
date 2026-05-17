import os
import hashlib
import pandas as pd
from datetime import datetime

COLUMN_MAP = {
    "EXCHANGE": "exchange",
    "CONTRACT": "contract",
    "BUY SELL": "buy_sell",
    "ORDER TYPE": "order_type",
    "ORDER QTY": "order_qty",
    "ORDER PRICE": "order_price",
    "ORDER STATUS": "order_status",
    "EXECUTED QTY": "executed_qty",
    "EXEC PRICE": "exec_price",
    "REQUEST STATUS": "request_status",
    "TRIGGER PRICE": "trigger_price",
    "SK ORDER ID": "sk_order_id",
    "DISCLOSED QTY": "disclosed_qty",
    "EXCHANGE ORDER ID": "exchange_order_id",
    "EXCH ACK TIME": "exch_ack_time",
    "SK ORDER DATE TIME": "sk_order_date_time",
    "LAST MOD TIME": "last_mod_time",
    "AFTER HOUR": "after_hour",
    "PREV OPEN QTY": "prev_open_qty",
    "POI": "poi",
    "MIF": "mif",
    "SEGMENT": "segment",
    "CHANNEL CODE": "channel_code",
    "SCRIP CODE": "scrip_code",
    "INSTRUMENT TYPE": "instrument_type",
    "EXPIRY DATE": "expiry_date",
    "OPTION TYPE": "option_type",
    "STRIKE PRICE": "strike_price",
    "CA LEVEL": "ca_level",
    "TRADER ID": "trader_id",
    "RMS CODE": "rms_code",
    "GOOD TILL": "good_till",
    "GOOD TILL DATE": "good_till_date",
}


def _safe_val(val, cast=None):
    if val is None:
        return None
    try:
        import math
        if isinstance(val, float) and math.isnan(val):
            return None
    except Exception:
        pass
    if cast:
        try:
            return cast(val)
        except Exception:
            return None
    return str(val) if not isinstance(val, (int, float)) else val


def parse_excel(filepath: str) -> list[dict]:
    """Parse TradeTiger Excel file and return list of row dicts."""
    try:
        ext = os.path.splitext(filepath)[1].lower()
        engine = "xlrd" if ext == ".xls" else "openpyxl"
        df = pd.read_excel(filepath, engine=engine)
    except Exception as e:
        raise ValueError(f"Cannot read Excel file: {e}")

    # Normalise column names (strip whitespace)
    df.columns = [c.strip() for c in df.columns]

    missing = [c for c in COLUMN_MAP if c not in df.columns]
    if missing:
        raise ValueError(f"Missing expected columns: {missing}")

    rows = []
    for _, row in df.iterrows():
        record = {}
        for excel_col, db_col in COLUMN_MAP.items():
            val = row.get(excel_col)
            if db_col in ("order_qty", "executed_qty", "disclosed_qty", "prev_open_qty",
                          "mif", "segment", "ca_level", "trigger_price"):
                record[db_col] = _safe_val(val, int)
            elif db_col in ("order_price", "exec_price", "strike_price"):
                record[db_col] = _safe_val(val, float)
            elif db_col in ("sk_order_id", "exchange_order_id"):
                record[db_col] = _safe_val(val, lambda x: int(float(x)))
            else:
                record[db_col] = _safe_val(val)
        rows.append(record)

    return rows


def file_hash(filepath: str) -> str:
    h = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()
