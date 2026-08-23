from app import stripe_client


def test_stub_mode_is_default_without_a_key(monkeypatch):
    monkeypatch.delenv("STRIPE_SECRET_KEY", raising=False)
    monkeypatch.delenv("STRIPE_MODE", raising=False)
    assert stripe_client.mode() == "stub"


def test_stub_creates_an_intent(client):
    intent = stripe_client.create_payment_intent(100)
    assert intent["amount"] == 100
    assert intent["status"] == "succeeded"


def test_stub_creates_and_lists_refunds(client):
    intent = stripe_client.create_payment_intent(100)
    stripe_client.create_refund(intent["id"], 50)
    stripe_client.create_refund(intent["id"], 25)
    listed = stripe_client.list_refunds(intent["id"])
    assert len(listed) == 2
    assert sum(r["amount"] for r in listed) == 75


def test_stub_refunds_are_scoped_to_the_intent(client):
    a = stripe_client.create_payment_intent(100)
    b = stripe_client.create_payment_intent(100)
    stripe_client.create_refund(a["id"], 10)
    assert stripe_client.list_refunds(b["id"]) == []
