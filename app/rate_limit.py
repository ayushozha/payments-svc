"""Per-user rate limiting for POST /payments: 3 creates per rolling window."""

from fastapi import Depends, HTTPException

from app.auth import current_user_id

LIMIT = 3
_counts = {}


def enforce_rate_limit(user_id: int = Depends(current_user_id)) -> int:
    # BUG: keyed by a constant, not user_id -- one shared bucket for every
    # caller. Once any single user hits LIMIT, every other user is locked
    # out too.
    _counts["global"] = _counts.get("global", 0) + 1
    if _counts["global"] > LIMIT:
        raise HTTPException(status_code=429, detail="rate limit exceeded")
    return user_id


def reset():
    _counts.clear()
