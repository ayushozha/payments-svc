"""Admin routes. Every one of them declares the role it needs."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app import db
from app.auth import require_role
from app.payments import serialize

router = APIRouter()


class UserIn(BaseModel):
    id: int = None
    role: str = "customer"


@router.post("/admin/users", status_code=201)
def create_user(body: UserIn, actor: int = Depends(require_role("admin"))):
    if body.role not in ("customer", "finance", "admin"):
        raise HTTPException(status_code=400, detail="unknown role")
    user = db.create_user(body.id, body.role)
    return {"id": user["id"], "role": user["role"]}


@router.get("/admin/payments")
def list_payments(actor: int = Depends(require_role("admin"))):
    return [serialize(p) for p in db.list_payments()]
