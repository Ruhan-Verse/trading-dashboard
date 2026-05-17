from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, BigInteger,
    DateTime, ForeignKey, UniqueConstraint, Index, Text
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client_name = Column(String(200), nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    uploads = relationship("Upload", back_populates="client", cascade="all, delete-orphan")
    trades = relationship("Trade", back_populates="client", cascade="all, delete-orphan")


class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    filename = Column(String(500), nullable=False)
    original_filename = Column(String(500), nullable=False)
    upload_time = Column(DateTime, default=datetime.utcnow)
    total_rows = Column(Integer, default=0)
    inserted_rows = Column(Integer, default=0)
    duplicate_rows = Column(Integer, default=0)
    failed_rows = Column(Integer, default=0)

    client = relationship("Client", back_populates="uploads")

    __table_args__ = (
        Index("ix_uploads_client_id", "client_id"),
        Index("ix_uploads_upload_time", "upload_time"),
    )


class Trade(Base):
    __tablename__ = "trades"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)

    # Core fields mapped from Excel
    exchange = Column(String(50))
    contract = Column(String(200))
    buy_sell = Column(String(10))
    order_type = Column(String(50))
    order_qty = Column(Integer)
    order_price = Column(Float)
    order_status = Column(String(100))
    executed_qty = Column(Integer)
    exec_price = Column(Float)
    request_status = Column(String(100))
    trigger_price = Column(Float)
    sk_order_id = Column(BigInteger)
    disclosed_qty = Column(Integer)
    exchange_order_id = Column(BigInteger)
    exch_ack_time = Column(String(50))
    sk_order_date_time = Column(String(50))
    last_mod_time = Column(String(50))
    after_hour = Column(String(5))
    prev_open_qty = Column(Integer)
    poi = Column(String(20))
    mif = Column(Integer)
    segment = Column(Integer)
    channel_code = Column(String(50))
    scrip_code = Column(String(50))
    instrument_type = Column(String(50))
    expiry_date = Column(String(50))
    option_type = Column(String(20))
    strike_price = Column(Float)
    ca_level = Column(Integer)
    trader_id = Column(Text)
    rms_code = Column(String(100))
    good_till = Column(String(50))
    good_till_date = Column(String(50))

    created_at = Column(DateTime, default=datetime.utcnow)

    client = relationship("Client", back_populates="trades")

    __table_args__ = (
        UniqueConstraint("client_id", "sk_order_id", name="uq_client_sk_order"),
        Index("ix_trades_client_id", "client_id"),
        Index("ix_trades_order_status", "order_status"),
        Index("ix_trades_sk_order_date_time", "sk_order_date_time"),
        Index("ix_trades_instrument_type", "instrument_type"),
        Index("ix_trades_contract", "contract"),
    )
