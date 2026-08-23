def test_empty_account(client):
    body = client.get("/accounts/1").json()
    assert body == {"user_id": 1, "paid_total": 0, "refunded_total": 0,
                    "payments": 0, "refunds": 0}


def test_paid_total_sums_payments(client, seed_payment):
    seed_payment(user_id=1, amount=100)
    seed_payment(user_id=1, amount=250)
    body = client.get("/accounts/1").json()
    assert body["paid_total"] == 350
    assert body["payments"] == 2


def test_account_isolates_users(client, seed_payment):
    seed_payment(user_id=1, amount=100)
    seed_payment(user_id=2, amount=999)
    assert client.get("/accounts/1").json()["paid_total"] == 100


def test_customer_cannot_read_another_account(as_user, seed_payment):
    seed_payment(user_id=1, amount=100)
    assert as_user(2).get("/accounts/1").status_code == 403


def test_finance_can_read_any_account(as_user, seed_payment):
    seed_payment(user_id=1, amount=100)
    assert as_user(3).get("/accounts/1").status_code == 200


def test_missing_account_is_404(client):
    assert client.get("/accounts/9999").status_code == 404


def test_refunded_total_starts_at_zero(client, seed_payment):
    seed_payment(user_id=1, amount=100)
    assert client.get("/accounts/1").json()["refunded_total"] == 0
