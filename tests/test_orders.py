import json
from decimal import Decimal

import pytest


def test_get_order(client):
    res = client.get("/orders/ORD-1001")
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == "$25.00"
    assert body["remaining"] == "$25.00"
    assert body["card_last4"] == "4242"
    assert "card_number" not in body


def test_unknown_order_is_404(client):
    assert client.get("/orders/ORD-9999").status_code == 404


def test_full_refund(client):
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": 25})
    assert res.status_code == 201
    assert res.json()["amount"] == "$25.00"
    assert res.json()["order"]["remaining"] == "$0.00"


def test_partial_refund_whole_dollars(client):
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": 10})
    assert res.status_code == 201
    assert res.json()["order"]["remaining"] == "$15.00"


@pytest.mark.parametrize(
    "amount, cents, remaining",
    [("19.99", 1999, "$5.01"), ("0.29", 29, "$24.71"), ("4.35", 435, "$20.65")],
)
def test_partial_refund_with_cents(client, amount, cents, remaining):
    # Sent as a JSON number, as existing clients do. Regression: these came out a cent short.
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": float(amount)})
    assert res.status_code == 201
    body = res.json()
    assert body["amount_cents"] == cents
    assert body["amount"] == f"${amount}"
    assert body["order"]["remaining"] == remaining


def test_partial_refund_amount_as_string(client):
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": "19.99"})
    assert res.status_code == 201
    assert res.json()["amount_cents"] == 1999


def test_partial_refund_leading_decimal_point(client):
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": ".50"})
    assert res.status_code == 201
    assert res.json()["amount_cents"] == 50


def test_settlement_report_totals_exact_cents(client):
    client.post("/refunds", json={"order_id": "ORD-1001", "amount": 19.99})
    client.post("/refunds", json={"order_id": "ORD-1001", "amount": "0.29"})
    res = client.get("/reports/settlement")
    assert res.status_code == 200
    # Parse numbers as Decimal so the test itself never compares floats.
    body = json.loads(res.text, parse_float=Decimal)
    assert body["refunded_total_cents"] == 2028
    assert body["refunded_total"] == Decimal("20.28")  # still a JSON number, as before
    assert body["refund_count"] == 2


def test_refund_rejects_fractional_cents(client):
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": "19.999"})
    assert res.status_code == 422


def test_refund_cannot_exceed_remaining(client):
    client.post("/refunds", json={"order_id": "ORD-1001", "amount": 20})
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": 10})
    assert res.status_code == 422


def test_refund_must_be_positive(client):
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": 0})
    assert res.status_code == 422


def test_index_page_served(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "Refunds console" in res.text
