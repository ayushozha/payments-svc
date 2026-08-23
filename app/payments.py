"""Payments: create one, read one back."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app import db, stripe_client
from app.auth import current_user_id
from app.rate_limit import enforce_rate_limit

router = APIRouter()

DEFAULT_REFUNDABLE_RATIO = 0.5


class PaymentIn(BaseModel):
    amount: int = Field(gt=0)
    refundable: int = Field(default=None, ge=0)


def serialize(payment):
    return {
        "id": payment["id"],
        "user_id": payment["user_id"],
        "amount": payment["amount"],
        "refundable": payment["refundable"],
        "stripe_payment_intent": payment["stripe_payment_intent"],
        "refunded": bool(payment["refunded"]),
    }


@router.post("/payments", status_code=201)
def create_payment(body: PaymentIn, user_id: int = Depends(enforce_rate_limit)):
    refundable = (
        body.refundable
        if body.refundable is not None
        else int(body.amount * DEFAULT_REFUNDABLE_RATIO)
    )
    if refundable > body.amount:
        raise HTTPException(status_code=400, detail="refundable cannot exceed amount")
    intent = stripe_client.create_payment_intent(body.amount)
    payment = db.create_payment(user_id, body.amount, refundable, intent["id"])
    return serialize(payment)


@router.get("/payments/{payment_id}")
def read_payment(payment_id: int, user_id: int = Depends(current_user_id)):
    payment = db.get_payment(payment_id)
    if payment is None:
        raise HTTPException(status_code=404, detail="no such payment")
    if payment["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="not your payment")
    return serialize(payment)
