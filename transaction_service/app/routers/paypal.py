import uuid
import structlog

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models import Transaction, TxStatus
from app.schemas import PayPalCreateRequest, PayPalCreateResponse, PayPalCaptureRequest, PayPalWebhookPayload
from app.queue import publish_transaction_event

router = APIRouter(prefix="/payments/paypal", tags=["paypal"])
logger = structlog.get_logger("paypal")

_mock_payments: dict[str, dict] = {}


@router.post("/create", response_model=PayPalCreateResponse)
def create_payment(data: PayPalCreateRequest, db: Session = Depends(get_db)):
    tx = db.execute(select(Transaction).where(Transaction.id == data.transaction_id)).scalar_one_or_none()
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")

    payment_id = f"PAY-{uuid.uuid4().hex[:16].upper()}"
    _mock_payments[payment_id] = {"transaction_id": tx.id, "amount": tx.amount, "status": "created"}
    tx.paypal_payment_id = payment_id
    tx.status = TxStatus.processing
    db.flush()

    logger.info("paypal_payment_created", payment_id=payment_id, transaction_id=tx.id)
    return PayPalCreateResponse(
        payment_id=payment_id, status="created",
        approval_url=f"https://mock-paypal.example.com/approve/{payment_id}",
    )


@router.post("/capture")
def capture_payment(data: PayPalCaptureRequest, db: Session = Depends(get_db)):
    payment = _mock_payments.get(data.payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    payment["status"] = "captured"

    tx = db.execute(select(Transaction).where(Transaction.paypal_payment_id == data.payment_id)).scalar_one_or_none()
    if tx:
        tx.status = TxStatus.completed
        db.flush()
        publish_transaction_event(tx.account_id, tx.amount, tx.type)

    logger.info("paypal_payment_captured", payment_id=data.payment_id)
    return {"payment_id": data.payment_id, "status": "captured"}


@router.post("/webhook")
def paypal_webhook(payload: PayPalWebhookPayload, db: Session = Depends(get_db)):
    logger.info("paypal_webhook_received", event_type=payload.event_type, payment_id=payload.payment_id)
    if payload.event_type == "PAYMENT.CAPTURE.COMPLETED":
        tx = db.execute(
            select(Transaction).where(Transaction.paypal_payment_id == payload.payment_id)
        ).scalar_one_or_none()
        if tx:
            tx.status = TxStatus.completed
            db.flush()
            publish_transaction_event(tx.account_id, tx.amount, tx.type)
    return {"status": "ok"}
