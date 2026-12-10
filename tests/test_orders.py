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
    ("amount", "cents", "formatted", "remaining"),
    [
        ("19.99", 1999, "$19.99", "$5.01"),  # string, as the console sends it
        (19.99, 1999, "$19.99", "$5.01"),  # JSON number, as other clients send it
        ("0.29", 29, "$0.29", "$24.71"),
        (0.29, 29, "$0.29", "$24.71"),
    ],
)
def test_partial_refund_with_cents(client, amount, cents, formatted, remaining):
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": amount})
    assert res.status_code == 201
    body = res.json()
    assert body["amount_cents"] == cents
    assert body["amount"] == formatted
    assert body["order"]["remaining"] == remaining


def test_cents_refunds_settle_exactly(client):
    client.post("/refunds", json={"order_id": "ORD-1001", "amount": "19.99"})
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": "5.01"})
    assert res.status_code == 201
    assert res.json()["order"]["remaining"] == "$0.00"
    report = client.get("/reports/settlement").json()
    assert report == {"refunded_total_cents": 2500, "refund_count": 2}


def test_refund_cannot_exceed_remaining(client):
    client.post("/refunds", json={"order_id": "ORD-1001", "amount": 20})
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": 10})
    assert res.status_code == 422


def test_refund_must_be_positive(client):
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": 0})
    assert res.status_code == 422


@pytest.mark.parametrize(
    "amount",
    [
        "0.004",  # fraction of a cent: would record a $0.00 refund
        "5.015",  # fraction of a cent: would refund more than requested
        "1e30",  # too many digits: overflowed Decimal precision into a 500
        "10000000000.00",  # one digit past the 12-digit cap
    ],
)
def test_refund_amount_must_be_whole_cents_and_bounded(client, amount):
    res = client.post("/refunds", json={"order_id": "ORD-1001", "amount": amount})
    assert res.status_code == 422
    assert client.get("/reports/settlement").json()["refund_count"] == 0


def test_index_page_served(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "Refunds console" in res.text


def test_settlement_report_contract(client):
    client.post("/refunds", json={"order_id": "ORD-1001", "amount": 10})
    client.post("/refunds", json={"order_id": "ORD-1001", "amount": 5})
    res = client.get("/reports/settlement")
    assert res.status_code == 200
    assert res.json() == {"refunded_total_cents": 1500, "refund_count": 2}
