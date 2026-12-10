from payments.ledger import ledger

REFUND = {"order_id": "ORD-1001", "amount": 5}


def test_repeat_with_same_key_refunds_once(client):
    headers = {"Idempotency-Key": "key-123"}
    first = client.post("/refunds", json=REFUND, headers=headers)
    second = client.post("/refunds", json=REFUND, headers=headers)
    assert first.status_code == 201
    assert second.status_code == 201
    assert second.json() == first.json()
    assert len(ledger.entries) == 1
    assert client.get("/orders/ORD-1001").json()["remaining"] == "$20.00"


def test_different_keys_refund_twice(client):
    client.post("/refunds", json=REFUND, headers={"Idempotency-Key": "a"})
    client.post("/refunds", json=REFUND, headers={"Idempotency-Key": "b"})
    assert len(ledger.entries) == 2


def test_key_reused_with_different_body_is_rejected(client):
    client.post("/refunds", json=REFUND, headers={"Idempotency-Key": "key-123"})
    res = client.post(
        "/refunds",
        json={"order_id": "ORD-1001", "amount": 6},
        headers={"Idempotency-Key": "key-123"},
    )
    assert res.status_code == 422
    assert len(ledger.entries) == 1


def test_no_key_keeps_existing_behaviour(client):
    client.post("/refunds", json=REFUND)
    client.post("/refunds", json=REFUND)
    assert len(ledger.entries) == 2
