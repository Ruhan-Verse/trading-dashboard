# TradePilot — Setup & Run Guide

## Quick Start

### 1. Setup Virtual Env
```bash
python -m venv myenv
```
Activate it:
Windows
```bash
myenv\Scripts\activate
```
Linux
```bash
source myenv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Server
```bash
cd backend
python app.py
```
Server runs at: http://localhost:5000

---

## Project Structure
```
trading_dashboard/
├── backend/
│   ├── app.py                  # Flask app factory + entry point
│   ├── models/
│   │   ├── models.py           # SQLAlchemy ORM (Client, Upload, Trade)
│   │   └── database.py         # Engine, session, init_db()
│   ├── routes/
│   │   ├── upload_routes.py    # POST /api/upload
│   │   ├── dashboard_routes.py # GET  /api/dashboard
│   │   ├── trades_routes.py    # GET  /api/trades
│   │   └── clients_routes.py   # GET  /api/clients, /api/client/<id>
│   ├── services/
│   │   ├── parser.py           # Excel → list[dict] (Pandas)
│   │   └── upload_service.py   # Business logic: insert trades, dedup
│   └── uploads/                # Saved Excel files (auto-created)
├── frontend/
│   └── index.html              # Complete SPA (HTML + CSS + JS)
├── requirements.txt
└── README.md
```

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | /api/upload | Upload Excel file for a client |
| GET | /api/dashboard | Summary stats cards |
| GET | /api/trades | Paginated/filtered trade list |
| GET | /api/clients | All clients with counts |
| GET | /api/client/<id> | Single client + upload history |

### POST /api/upload
- #The data uploaded will be the daily trading data per client from TradeTiger platform.
- Form-data: `file` (XLS/XLSX), `client_name` (string)
- Returns: `{ client, inserted_rows, duplicate_rows, failed_rows, total_rows }`

### GET /api/trades (query params)
- `page`, `per_page` (max 200)
- `client_id`, `order_status`, `buy_sell`, `instrument_type`, `option_type`
- `date` (YYYY-MM-DD), `search` (contract/scrip/exchange)
- `sort_by`, `sort_dir` (asc|desc)

---

## Excel Column Mapping (TradeTiger format)

| Excel Column | DB Field |
|---|---|
| EXCHANGE | exchange |
| CONTRACT | contract |
| BUY SELL | buy_sell |
| ORDER TYPE | order_type |
| ORDER QTY | order_qty |
| ORDER PRICE | order_price |
| ORDER STATUS | order_status |
| EXECUTED QTY | executed_qty |
| EXEC PRICE | exec_price |
| REQUEST STATUS | request_status |
| SK ORDER ID | sk_order_id (unique key) |
| EXCHANGE ORDER ID | exchange_order_id |
| EXCH ACK TIME | exch_ack_time |
| SK ORDER DATE TIME | sk_order_date_time |
| SCRIP CODE | scrip_code |
| INSTRUMENT TYPE | instrument_type |
| EXPIRY DATE | expiry_date |
| OPTION TYPE | option_type |
| STRIKE PRICE | strike_price |
| TRADER ID | trader_id |
| RMS CODE | rms_code |
| GOOD TILL | good_till |
| GOOD TILL DATE | good_till_date |

---

## Duplicate Prevention
- Unique constraint: `UNIQUE(client_id, sk_order_id)`
- Re-uploading same file returns 0 inserted + all rows as duplicates
- Original files saved with timestamp prefix in `backend/uploads/`

---

## Database
- SQLite file: `backend/trading.db`
- Auto-created on first run via `init_db()`
- Indexes on: client_id, order_status, sk_order_date_time, instrument_type, contract
