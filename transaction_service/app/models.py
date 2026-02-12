from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SAEnum
from sqlalchemy.sql import func
import enum

from app.database import Base


class TxType(str, enum.Enum):
    deposit = "deposit"
    withdrawal = "withdrawal"
    payment = "payment"


class TxStatus(str, enum.Enum):
    pending = "pending"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, nullable=False, index=True)
    amount = Column(Float, nullable=False)
    type = Column(SAEnum(TxType), nullable=False)
    status = Column(SAEnum(TxStatus), default=TxStatus.pending, nullable=False)
    idempotency_key = Column(String(255), unique=True, nullable=True)
    paypal_payment_id = Column(String(100), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
