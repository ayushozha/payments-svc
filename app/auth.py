"""Auth convention for this service.

Callers identify themselves with the `X-User-Id` header. Routes that are not
open to every customer declare the role they need with `require_role`:

    @router.get("/admin/payments")
    def admin_payments(actor: int = Depends(require_role("admin"))):
        ...

Roles are `customer`, `finance` and `admin`. Anything that moves money on
behalf of someone else belongs behind `require_role("finance")`.
"""

from fastapi import Depends, Header, HTTPException

from app import db


def current_user_id(x_user_id: str = Header(default=None, alias="X-User-Id")) -> int:
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="X-User-Id header required")
    try:
        user_id = int(x_user_id)
    except (TypeError, ValueError):
        raise HTTPException(status_code=401, detail="X-User-Id must be an integer")
    if db.get_user(user_id) is None:
        raise HTTPException(status_code=401, detail="unknown user")
    return user_id


def require_role(role: str):
    """Dependency factory: 403 unless the caller holds `role`."""

    def dependency(user_id: int = Depends(current_user_id)) -> int:
        user = db.get_user(user_id)
        if user["role"] != role:
            raise HTTPException(status_code=403, detail=f"{role} role required")
        return user_id

    return dependency
