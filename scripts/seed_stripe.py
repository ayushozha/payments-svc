#!/usr/bin/env python3
"""Create one confirmed test PaymentIntent and write its id to seed.json.

The arena reads seed.json to show the refunds on that intent in the Stripe
test dashboard. Requires a real STRIPE_SECRET_KEY (test mode); without one
this exits rather than writing a made-up id.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import stripe_client  # noqa: E402

DEST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "seed.json")


def main():
    if not os.environ.get("STRIPE_SECRET_KEY"):
        print("STRIPE_SECRET_KEY is unset — refusing to write a fake intent id",
              file=sys.stderr)
        return 1
    os.environ["STRIPE_MODE"] = "test"
    intent = stripe_client.create_payment_intent(10000)
    with open(DEST, "w", encoding="utf-8") as fh:
        json.dump({"stripe_payment_intent": intent["id"], "amount": intent["amount"],
                   "mode": "test"}, fh, indent=2)
    print(f"seeded {intent['id']} -> {DEST}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
