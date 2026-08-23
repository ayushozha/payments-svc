"""STRIPE_MODE=stub|test.

`test` talks to real Stripe with a test key. `stub` is an in-memory fake with
the same three calls, so the suite runs with no network and no key. Default is
`stub` unless STRIPE_SECRET_KEY is set.
"""

import itertools
import os

_counter = itertools.count(1)
_stub_intents = {}
_stub_refunds = {}


def mode():
    if os.environ.get("STRIPE_MODE"):
        return os.environ["STRIPE_MODE"]
    return "test" if os.environ.get("STRIPE_SECRET_KEY") else "stub"


def _client():
    import stripe

    stripe.api_key = os.environ["STRIPE_SECRET_KEY"]
    return stripe


def create_payment_intent(amount, currency="usd"):
    if mode() == "stub":
        pi_id = f"pi_stub_{next(_counter)}"
        _stub_intents[pi_id] = {"id": pi_id, "amount": amount, "currency": currency,
                                "status": "succeeded"}
        return _stub_intents[pi_id]
    intent = _client().PaymentIntent.create(
        amount=amount,
        currency=currency,
        payment_method="pm_card_visa",
        confirm=True,
        automatic_payment_methods={"enabled": True, "allow_redirects": "never"},
    )
    return {"id": intent["id"], "amount": intent["amount"],
            "currency": intent["currency"], "status": intent["status"]}


def create_refund(payment_intent, amount):
    if mode() == "stub":
        re_id = f"re_stub_{next(_counter)}"
        _stub_refunds[re_id] = {"id": re_id, "payment_intent": payment_intent,
                                "amount": amount, "status": "succeeded"}
        return _stub_refunds[re_id]
    refund = _client().Refund.create(payment_intent=payment_intent, amount=amount)
    return {"id": refund["id"], "payment_intent": payment_intent,
            "amount": refund["amount"], "status": refund["status"]}


def list_refunds(payment_intent):
    if mode() == "stub":
        return [r for r in _stub_refunds.values() if r["payment_intent"] == payment_intent]
    return list(_client().Refund.list(payment_intent=payment_intent, limit=100)["data"])


def reset_stub():
    _stub_intents.clear()
    _stub_refunds.clear()
