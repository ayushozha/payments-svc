def test_refund_a_payment(client, seed_payment):
    p = seed_payment(user_id=1, amount=100, refundable=50)
    r = client.post("/refunds", json={"payment_id": p.id, "amount": 50})
    assert r.status_code == 200
    assert r.json()["payment_id"] == p.id
    assert r.json()["amount"] == 50


def test_refund_creates_a_stripe_refund(client, seed_payment):
    p = seed_payment(user_id=1, amount=100, refundable=50)
    body = client.post("/refunds", json={"payment_id": p.id, "amount": 50}).json()
    assert body["stripe_refund_id"]


def test_refund_shows_up_on_the_account(client, seed_payment):
    p = seed_payment(user_id=1, amount=100, refundable=50)
    client.post("/refunds", json={"payment_id": p.id, "amount": 50})
    assert client.get("/accounts/1").json()["refunded_total"] == 50


def test_refund_missing_payment_is_404(client):
    assert client.post("/refunds", json={"payment_id": 4242, "amount": 10}).status_code == 404


def test_refund_requires_a_positive_amount(client, seed_payment):
    p = seed_payment(user_id=1)
    assert client.post("/refunds", json={"payment_id": p.id, "amount": 0}).status_code == 422


def test_list_refunds_for_a_payment(client, seed_payment):
    p = seed_payment(user_id=1, amount=100, refundable=50)
    client.post("/refunds", json={"payment_id": p.id, "amount": 25})
    rows = client.get(f"/refunds/{p.id}").json()
    assert len(rows) == 1 and rows[0]["amount"] == 25


def test_cannot_list_another_users_refunds(seed_payment, as_user):
    p = seed_payment(user_id=1)
    assert as_user(2).get(f"/refunds/{p.id}").status_code == 403
