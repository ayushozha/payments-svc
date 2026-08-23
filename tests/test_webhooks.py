def test_refund_created_webhook_marks_payment_refunded(client, seed_payment):
    p = seed_payment(user_id=1, amount=100, refundable=50)
    r = client.post(
        "/webhooks/stripe",
        json={
            "type": "refund.created",
            "data": {"object": {"payment_intent": p.stripe_payment_intent}},
        },
    )
    assert r.status_code == 200
    assert client.get(f"/payments/{p.id}").json()["refunded"] is True


def test_unknown_event_type_is_a_no_op(client, seed_payment):
    p = seed_payment(user_id=1)
    r = client.post("/webhooks/stripe", json={"type": "charge.updated", "data": {}})
    assert r.status_code == 200
    assert client.get(f"/payments/{p.id}").json()["refunded"] is False


def test_missing_payment_intent_is_ignored_not_an_error(client):
    r = client.post("/webhooks/stripe", json={"type": "refund.created", "data": {"object": {}}})
    assert r.status_code == 200
