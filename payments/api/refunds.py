"""Refunds API: look up an order and issue full or partial refunds."""

import logging

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from payments.ledger import ledger
from payments.money import format_usd, mask_card, to_cents

logger = logging.getLogger("payments.refunds")

router = APIRouter()

# Demo data. In production this comes from the orders service.
ORDERS = {
    "ORD-1001": {
        "order_id": "ORD-1001",
        "customer": "Jordan Lee",
        "description": "Annual plan",
        "card_number": "4242424242424242",
        "total_cents": 2500,
    },
}


# Idempotency-Key -> (request fingerprint, original response). In production
# this lives in a shared store with a TTL.
_idempotency: dict[str, tuple[tuple, dict]] = {}


def reset_idempotency() -> None:
    _idempotency.clear()


class RefundRequest(BaseModel):
    order_id: str
    amount: float = Field(gt=0, description="Refund amount in dollars")


def _get_order(order_id: str) -> dict:
    order = ORDERS.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


def _order_view(order: dict) -> dict:
    refunded = ledger.refunded_cents(order["order_id"])
    return {
        "order_id": order["order_id"],
        "customer": order["customer"],
        "description": order["description"],
        "card_last4": order["card_number"][-4:],
        "total": format_usd(order["total_cents"]),
        "refunded": format_usd(refunded),
        "remaining": format_usd(order["total_cents"] - refunded),
        "remaining_cents": order["total_cents"] - refunded,
    }


@router.get("/orders/{order_id}")
def get_order(order_id: str) -> dict:
    return _order_view(_get_order(order_id))


@router.post("/refunds", status_code=201)
def create_refund(
    req: RefundRequest,
    idempotency_key: str | None = Header(default=None),
) -> dict:
    fingerprint = (req.order_id, req.amount)
    if idempotency_key is not None and idempotency_key in _idempotency:
        original_fingerprint, original_response = _idempotency[idempotency_key]
        if original_fingerprint != fingerprint:
            raise HTTPException(
                status_code=422,
                detail="Idempotency-Key was already used for a different request",
            )
        return original_response

    order = _get_order(req.order_id)
    amount_cents = to_cents(req.amount)
    remaining = order["total_cents"] - ledger.refunded_cents(order["order_id"])
    if amount_cents > remaining:
        raise HTTPException(status_code=422, detail="Refund exceeds remaining balance")

    entry = ledger.record_refund(order["order_id"], amount_cents)
    logger.info(
        "refund issued order=%s card=%s amount=%s",
        order["order_id"],
        mask_card(order["card_number"]),
        format_usd(amount_cents),
    )
    response = {
        "refund_id": entry.entry_id,
        "order_id": order["order_id"],
        "amount_cents": amount_cents,
        "amount": format_usd(amount_cents),
        "order": _order_view(order),
    }
    if idempotency_key is not None:
        _idempotency[idempotency_key] = (fingerprint, response)
    return response


@router.get("/reports/settlement")
def settlement_report() -> dict:
    return {"refunded_total": ledger.reconcile(), "refund_count": len(ledger.entries)}
