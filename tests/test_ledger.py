from decimal import Decimal

import pytest

from payments.ledger import Ledger
from payments.money import format_usd, mask_card, to_cents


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


@pytest.mark.parametrize(
    ("amount", "cents"),
    [
        # Amounts that float truncation turned into one cent less.
        ("0.29", 29),
        ("0.57", 57),
        ("1.13", 113),
        ("1.15", 115),
        ("4.35", 435),
        ("19.99", 1999),
        ("999.99", 99999),
        ("25", 2500),
        ("0.01", 1),
    ],
)
def test_to_cents_is_exact(amount, cents):
    assert to_cents(Decimal(amount)) == cents
    assert to_cents(amount) == cents


def test_to_cents_rounds_half_up():
    assert to_cents(Decimal("5.015")) == 502
    assert to_cents(Decimal("5.014")) == 501


def test_mask_card_keeps_last_four():
    assert mask_card("4242424242424242") == "****4242"
