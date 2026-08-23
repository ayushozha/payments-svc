import pytest


def test_missing_header_is_401(client):
    client.headers.pop("X-User-Id")
    assert client.get("/payments/1").status_code == 401


def test_non_integer_header_is_401(client):
    client.headers.update({"X-User-Id": "not-a-number"})
    assert client.get("/payments/1").status_code == 401


def test_unknown_user_is_401(client):
    client.headers.update({"X-User-Id": "9999"})
    assert client.get("/payments/1").status_code == 401


def test_known_user_passes_auth(client, seed_payment):
    p = seed_payment(user_id=1)
    assert client.get(f"/payments/{p.id}").status_code == 200


@pytest.mark.parametrize("user_id,expected", [(1, 403), (2, 403), (3, 403), (4, 201)])
def test_require_role_admin_on_admin_users(as_user, user_id, expected):
    c = as_user(user_id)
    assert c.post("/admin/users", json={"role": "customer"}).status_code == expected


@pytest.mark.parametrize("user_id,expected", [(1, 403), (3, 403), (4, 200)])
def test_require_role_admin_on_admin_payments(as_user, user_id, expected):
    assert as_user(user_id).get("/admin/payments").status_code == expected
