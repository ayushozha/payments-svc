"""Inbound Stripe webhook: mark a payment refunded when Stripe tells us a
refund landed out of band (e.g. issued from the Stripe dashboard).
"""

from fastapi import APIRouter, Request

from app import db

router = APIRouter()


@router.post("/webhooks/stripe")
async def stripe_webhook(request: Request):
    body = await request.json()
    if body.get("type") != "refund.created":
        return {"received": True}

    intent = ((body.get("data") or {}).get("object") or {}).get("payment_intent")
    if not intent:
        return {"received": True}

    for payment in db.list_payments():
        if payment["stripe_payment_intent"] == intent:
            db.mark_refunded(payment["id"])
            break

    return {"received": True}
