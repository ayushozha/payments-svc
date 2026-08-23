# payments-svc

Small FastAPI payments service. **This repo is a test fixture for Code Arena —
the open PR deliberately contains planted, executable bugs. Do not use any of
this as a reference for handling real money.**

## Model

* `users(id, role)` — `customer`, `finance`, `admin`
* `payments(id, user_id, amount, refundable, stripe_payment_intent, refunded)`
* `refunds(id, payment_id, amount, stripe_refund_id)`

## Convention

Callers identify themselves with the `X-User-Id` header. Routes that are not
open to every customer declare the role they need:

```python
@router.get("/admin/payments")
def list_payments(actor: int = Depends(require_role("admin"))):
```

Anything that moves money on behalf of someone else belongs behind
`require_role("finance")`. See `app/auth.py`.

## Routes

| method | path | notes |
|---|---|---|
| POST | `/payments` | creates a Stripe PaymentIntent, then the row |
| GET | `/payments/{id}` | owner only |
| GET | `/accounts/{id}` | paid and refunded totals; customers see only their own |
| POST | `/admin/users` | `require_role("admin")` |
| GET | `/admin/payments` | `require_role("admin")` |

## Stripe

`STRIPE_MODE=stub|test`. `stub` is an in-memory fake with the same three calls,
so the suite runs with no network and no key. `test` uses the real SDK with a
test key. Default is `stub` unless `STRIPE_SECRET_KEY` is set.

## Run

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q
uvicorn app.main:app --reload
```
