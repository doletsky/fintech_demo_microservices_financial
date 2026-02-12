import structlog
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Optional

from app.database import get_db
from app.models import Transaction, TxStatus
from app.schemas import TransactionCreate, TransactionResponse
from app.queue import publish_transaction_event

router = APIRouter(prefix="/api/transactions", tags=["transactions"])
logger = structlog.get_logger("transactions")


@router.post("", response_model=TransactionResponse, status_code=201)
def create_transaction(
    data: TransactionCreate,
    idempotency_key: Optional[str] = Header(None, alias="Idempotency-Key"),
    db: Session = Depends(get_db),
):
    # Deduplicate
    if idempotency_key:
        existing = db.execute(
            select(Transaction).where(Transaction.idempotency_key == idempotency_key)
        ).scalar_one_or_none()
        if existing:
            logger.info("duplicate_request", idempotency_key=idempotency_key, transaction_id=existing.id)
            return existing

    tx = Transaction(
        account_id=data.account_id,
        amount=data.amount,
        type=data.type,
        idempotency_key=idempotency_key,
    )
    db.add(tx)
    db.flush()
    db.refresh(tx)

    logger.info("transaction_created", transaction_id=tx.id, account_id=tx.account_id, amount=tx.amount)
    return tx


@router.get("", response_model=list[TransactionResponse])
def list_transactions(db: Session = Depends(get_db)):
    result = db.execute(select(Transaction).order_by(Transaction.created_at.desc()).limit(100))
    return result.scalars().all()


@router.get("/{tx_id}", response_model=TransactionResponse)
def get_transaction(tx_id: int, db: Session = Depends(get_db)):
    tx = db.execute(select(Transaction).where(Transaction.id == tx_id)).scalar_one_or_none()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return tx


@router.post("/{tx_id}/complete", response_model=TransactionResponse)
def complete_transaction(tx_id: int, db: Session = Depends(get_db)):
    tx = db.execute(select(Transaction).where(Transaction.id == tx_id)).scalar_one_or_none()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    tx.status = TxStatus.completed
    db.flush()
    db.refresh(tx)

    # Publish event to update account balance
    publish_transaction_event(tx.account_id, tx.amount, tx.type)

    logger.info("transaction_completed", transaction_id=tx.id)
    return tx
