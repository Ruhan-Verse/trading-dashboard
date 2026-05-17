from flask import Blueprint, request, jsonify
from sqlalchemy import or_, func
from models.database import SessionLocal
from models.models import Trade, Client

trades_bp = Blueprint("trades", __name__)


def trade_to_dict(trade: Trade, client_name: str = None) -> dict:
    return {
        "id": trade.id,
        "client_id": trade.client_id,
        "client_name": client_name or "",
        "exchange": trade.exchange,
        "contract": trade.contract,
        "buy_sell": trade.buy_sell,
        "order_type": trade.order_type,
        "order_qty": trade.order_qty,
        "order_price": trade.order_price,
        "order_status": trade.order_status,
        "executed_qty": trade.executed_qty,
        "exec_price": trade.exec_price,
        "request_status": trade.request_status,
        "sk_order_id": trade.sk_order_id,
        "exchange_order_id": str(trade.exchange_order_id) if trade.exchange_order_id else "",
        "exch_ack_time": trade.exch_ack_time,
        "sk_order_date_time": trade.sk_order_date_time,
        "scrip_code": trade.scrip_code,
        "instrument_type": trade.instrument_type,
        "expiry_date": trade.expiry_date,
        "option_type": trade.option_type,
        "strike_price": trade.strike_price,
        "trader_id": str(trade.trader_id) if trade.trader_id else "",
        "rms_code": trade.rms_code,
        "good_till": trade.good_till,
        "good_till_date": trade.good_till_date,
        "created_at": trade.created_at.isoformat() if trade.created_at else "",
    }


@trades_bp.route("/trades", methods=["GET"])
def get_trades():
    db = SessionLocal()
    try:
        q = db.query(Trade, Client.client_name).join(Client, Trade.client_id == Client.id)

        # Filters
        client_id = request.args.get("client_id")
        if client_id:
            q = q.filter(Trade.client_id == int(client_id))

        order_status = request.args.get("order_status")
        if order_status:
            q = q.filter(Trade.order_status == order_status)

        buy_sell = request.args.get("buy_sell")
        if buy_sell:
            q = q.filter(Trade.buy_sell == buy_sell)

        instrument_type = request.args.get("instrument_type")
        if instrument_type:
            q = q.filter(Trade.instrument_type == instrument_type)

        option_type = request.args.get("option_type")
        if option_type:
            q = q.filter(Trade.option_type == option_type)

        contract = request.args.get("contract")
        if contract:
            q = q.filter(Trade.contract.ilike(f"%{contract}%"))

        date = request.args.get("date")  # expects YYYY-MM-DD
        if date:
            q = q.filter(Trade.sk_order_date_time.like(f"{date}%"))

        search = request.args.get("search")
        if search:
            s = f"%{search}%"
            q = q.filter(or_(
                Trade.contract.ilike(s),
                Trade.scrip_code.ilike(s),
                Trade.exchange.ilike(s),
                Trade.rms_code.ilike(s),
            ))

        # Sorting
        sort_by = request.args.get("sort_by", "sk_order_date_time")
        sort_dir = request.args.get("sort_dir", "desc")
        allowed_sorts = {
            "sk_order_date_time", "contract", "order_status", "order_qty",
            "order_price", "exec_price", "buy_sell", "created_at"
        }
        if sort_by not in allowed_sorts:
            sort_by = "sk_order_date_time"
        col = getattr(Trade, sort_by)
        q = q.order_by(col.desc() if sort_dir == "desc" else col.asc())

        # Pagination
        page = max(1, int(request.args.get("page", 1)))
        per_page = min(200, max(10, int(request.args.get("per_page", 50))))
        total = q.count()
        results = q.offset((page - 1) * per_page).limit(per_page).all()

        trades = [trade_to_dict(t, cn) for t, cn in results]

        return jsonify({
            "trades": trades,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page,
        })
    finally:
        db.close()
