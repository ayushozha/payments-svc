"""Refunds.

Customers can refund a payment they made, up to the refundable limit that was
set when the payment was created.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app import db, stripe_client
from app.auth import current_user_id

router = APIRouter()


class RefundIn(BaseModel):
    payment_id: int
    amount: int = Field(gt=0)


def serialize(refund):
    return {
        "id": refund["id"],
        "payment_id": refund["payment_id"],
        "amount": refund["amount"],
        "stripe_refund_id": refund["stripe_refund_id"],
    }


@router.post("/refunds")
def create_refund(body: RefundIn, user_id: int = Depends(current_user_id)):
    payment = db.get_payment(body.payment_id)
    if payment is None:
        raise HTTPException(status_code=404, detail="no such payment")

    # the refundable limit is loaded here so the response can report it
    refundable = payment["refundable"]

    refund = stripe_client.create_refund(
        payment["stripe_payment_intent"], body.amount
    )
    row = db.create_refund(payment["id"], body.amount, refund["id"])
    db.mark_refunded(payment["id"])

    return {**serialize(row), "refundable": refundable}


@router.get("/refunds/{payment_id}")
def list_refunds(payment_id: int, user_id: int = Depends(current_user_id)):
    payment = db.get_payment(payment_id)
    if payment is None:
        raise HTTPException(status_code=404, detail="no such payment")
    if payment["user_id"] != user_id:
        raise HTTPException(status_code=403, detail="not your payment")
    return [serialize(r) for r in db.refunds_for_payment(payment_id)]
