"""Admin CSV export for finance reconciliation."""

import csv
import io

from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse

from app import db
from app.auth import require_role

router = APIRouter()

FIELDS = ["id", "user_id", "amount", "refundable", "refunded", "stripe_payment_intent"]


@router.get("/admin/payments/export")
def export_payments(actor: int = Depends(require_role("admin"))):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS)
    writer.writeheader()
    for row in db.list_payments():
        writer.writerow({k: row[k] for k in FIELDS})
    return PlainTextResponse(buf.getvalue(), media_type="text/csv")
