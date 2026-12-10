from decimal import Decimal

import pytest

from payments.ledger import Ledger
from payments.money import format_usd, mask_card, to_cents


@pytest.mark.parametrize(
    "amount, cents",
    [("19.99", 1999), ("0.29", 29), ("4.35", 435), ("25", 2500)],
)
def test_to_cents_is_exact(amount, cents):
    assert to_cents(Decimal(amount)) == cents


def test_reconcile_is_exact_cents():
    ledger = Ledger()
    for _ in range(10):
        ledger.record_refund("ORD-1", 10)
    assert ledger.reconcile() == 100


def test_record_refund_tracks_cents():
    ledger = Ledger()
    ledger.record_refund("ORD-1", 500)
    ledger.record_refund("ORD-1", 300)
    ledger.record_refund("ORD-2", 100)
    assert ledger.refunded_cents("ORD-1") == 800
    assert ledger.refunded_cents("ORD-2") == 100


def test_reconcile_totals_all_refunds():
    ledger = Ledger()
    ledger.record_refund("ORD-1", 1000)
    ledger.record_refund("ORD-2", 500)
    assert ledger.reconcile() == 1500


def test_format_usd():
    assert format_usd(0) == "$0.00"
    assert format_usd(2500) == "$25.00"
    assert format_usd(123456) == "$1,234.56"


def test_mask_card_keeps_last_four():
    assert mask_card("4242424242424242") == "****4242"
