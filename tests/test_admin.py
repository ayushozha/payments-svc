def test_admin_creates_a_user(as_user):
    r = as_user(4).post("/admin/users", json={"id": 77, "role": "finance"})
    assert r.status_code == 201
    assert r.json() == {"id": 77, "role": "finance"}


def test_admin_rejects_unknown_role(as_user):
    assert as_user(4).post("/admin/users", json={"role": "wizard"}).status_code == 400


def test_admin_lists_payments(as_user, seed_payment):
    seed_payment(user_id=1, amount=100)
    seed_payment(user_id=2, amount=200)
    rows = as_user(4).get("/admin/payments").json()
    assert len(rows) == 2
    assert {r["amount"] for r in rows} == {100, 200}


def test_admin_payments_includes_every_user(as_user, seed_payment):
    seed_payment(user_id=2, amount=500)
    rows = as_user(4).get("/admin/payments").json()
    assert rows[0]["user_id"] == 2


def test_customer_cannot_list_payments(as_user):
    assert as_user(1).get("/admin/payments").status_code == 403


def test_finance_cannot_create_users(as_user):
    assert as_user(3).post("/admin/users", json={"role": "admin"}).status_code == 403
