from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TransactionCreate(BaseModel):
    account_id: int
    amount: float = Field(..., gt=0)
    type: str = Field(..., pattern="^(deposit|withdrawal|payment)$")


class TransactionResponse(BaseModel):
    id: int
    account_id: int
    amount: float
    type: str
    status: str
    idempotency_key: Optional[str]
    paypal_payment_id: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PayPalCreateRequest(BaseModel):
    transaction_id: int


class PayPalCreateResponse(BaseModel):
    payment_id: str
    status: str
    approval_url: str


class PayPalCaptureRequest(BaseModel):
    payment_id: str


class PayPalWebhookPayload(BaseModel):
    event_type: str
    payment_id: str
    status: str
