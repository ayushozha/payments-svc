"""Fixtures every test (and every exploit) uses: client, seed_payment, as_user."""

import os
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("STRIPE_MODE", "stub")

from app import db, rate_limit, stripe_client  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client():
    db.reset()
    stripe_client.reset_stub()
    rate_limit.reset()
    # a customer (1), a second customer (2), finance (3), admin (4)
    db.create_user(1, "customer")
    db.create_user(2, "customer")
    db.create_user(3, "finance")
    db.create_user(4, "admin")
    with TestClient(app) as c:
        c.headers.update({"X-User-Id": "1"})
        yield c


@pytest.fixture
def as_user(client):
    """Send subsequent requests as this user id."""

    def _as_user(user_id):
        client.headers.update({"X-User-Id": str(user_id)})
        return client

    return _as_user


class Payment:
    def __init__(self, row):
        self.id = row["id"]
        self.user_id = row["user_id"]
        self.amount = row["amount"]
        self.refundable = row["refundable"]
        self.stripe_payment_intent = row["stripe_payment_intent"]


@pytest.fixture
def seed_payment(client):
    """Create a payment directly, bypassing the API, and return it."""

    def _seed(user_id=1, amount=100, refundable=50):
        intent = stripe_client.create_payment_intent(amount)
        row = db.create_payment(user_id, amount, refundable, intent["id"])
        return Payment(row)

    return _seed
