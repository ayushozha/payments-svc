def test_create_payment(client):
    r = client.post("/payments", json={"amount": 100})
    assert r.status_code == 201
    body = r.json()
    assert body["amount"] == 100
    assert body["user_id"] == 1
    assert body["refunded"] is False
    assert body["stripe_payment_intent"]


def test_create_payment_default_refundable_is_half(client):
    assert client.post("/payments", json={"amount": 100}).json()["refundable"] == 50


def test_create_payment_explicit_refundable(client):
    r = client.post("/payments", json={"amount": 100, "refundable": 25})
    assert r.json()["refundable"] == 25


def test_refundable_above_amount_is_rejected(client):
    r = client.post("/payments", json={"amount": 100, "refundable": 500})
    assert r.status_code == 400


def test_zero_amount_is_rejected(client):
    assert client.post("/payments", json={"amount": 0}).status_code == 422


def test_negative_amount_is_rejected(client):
    assert client.post("/payments", json={"amount": -10}).status_code == 422


def test_read_payment(client, seed_payment):
    p = seed_payment(user_id=1, amount=250, refundable=100)
    body = client.get(f"/payments/{p.id}").json()
    assert body["id"] == p.id
    assert body["amount"] == 250
    assert body["refundable"] == 100


def test_read_missing_payment_is_404(client):
    assert client.get("/payments/4242").status_code == 404


def test_cannot_read_another_users_payment(seed_payment, as_user):
    p = seed_payment(user_id=1)
    assert as_user(2).get(f"/payments/{p.id}").status_code == 403


def test_each_payment_gets_its_own_intent(client):
    a = client.post("/payments", json={"amount": 100}).json()
    b = client.post("/payments", json={"amount": 100}).json()
    assert a["stripe_payment_intent"] != b["stripe_payment_intent"]
