"""Account view: what a user paid and what has been refunded to them."""

from fastapi import APIRouter, Depends, HTTPException

from app import db
from app.auth import current_user_id

router = APIRouter()


@router.get("/accounts/{account_id}")
def read_account(account_id: int, user_id: int = Depends(current_user_id)):
    if db.get_user(account_id) is None:
        raise HTTPException(status_code=404, detail="no such account")
    if account_id != user_id and db.get_user(user_id)["role"] == "customer":
        raise HTTPException(status_code=403, detail="not your account")
    payments = db.payments_for_user(account_id)
    refunds = db.refunds_for_user(account_id)
    return {
        "user_id": account_id,
        "paid_total": sum(p["amount"] for p in payments),
        "refunded_total": sum(r["amount"] for r in refunds),
        "payments": len(payments),
        "refunds": len(refunds),
    }
