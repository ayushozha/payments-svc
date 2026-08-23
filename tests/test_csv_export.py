def test_export_requires_admin(client, as_user):
    as_user(1)
    r = client.get("/admin/payments/export")
    assert r.status_code == 403


def test_export_returns_csv_with_header_and_rows(client, as_user, seed_payment):
    seed_payment(user_id=1, amount=25, refundable=25)
    as_user(4)  # admin, per conftest's seeded users
    r = client.get("/admin/payments/export")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/csv")
    lines = r.text.strip().splitlines()
    assert lines[0] == "id,user_id,amount,refundable,refunded,stripe_payment_intent"
    assert len(lines) == 2


def test_export_with_no_payments_is_header_only(client, as_user):
    as_user(4)
    r = client.get("/admin/payments/export")
    assert r.text.strip().splitlines() == ["id,user_id,amount,refundable,refunded,stripe_payment_intent"]


def test_finance_role_cannot_export(client, as_user):
    as_user(3)  # finance, per conftest's seeded users
    r = client.get("/admin/payments/export")
    assert r.status_code == 403
