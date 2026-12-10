from decimal import Decimal

import pytest

from payments.ledger import Ledger


@pytest.mark.parametrize("amount, cents, shown", [
    (19.99, 1999, "$19.99"),
    (4.35, 435, "$4.35"),
    (1.13, 113, "$1.13"),
    (10.15, 1015, "$10.15"),
    (0.01, 1, "$0.01"),
])
def test_partial_refund_is_exact(client, amount, cents, shown):
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": amount})
    assert res.status_code == 201
    assert res.json()["amount_cents"] == cents
    assert res.json()["amount"] == shown


def test_amount_with_fractional_cents_is_rejected(client):
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": 1.005})
    assert res.status_code == 422


def test_settlement_total_is_exact_decimal():
    ledger = Ledger()
    for _ in range(3):
        ledger.record_refund("ORD-1", 1)  # three one-cent refunds
    ledger.record_refund("ORD-2", 1999)
    assert ledger.reconcile() == Decimal("20.02")


def test_settlement_report_returns_exact_string(client):
    client.post("/refunds", json={"order_id": "ORD-1001", "amount": 19.99})
    assert client.get("/reports/settlement").json()["refunded_total"] == "19.99"
