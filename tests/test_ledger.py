from decimal import Decimal

from payments.ledger import Ledger
from payments.money import format_usd, mask_card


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
    assert ledger.reconcile() == Decimal("15.00")


def test_format_usd():
    assert format_usd(0) == "$0.00"
    assert format_usd(2500) == "$25.00"
    assert format_usd(123456) == "$1,234.56"


def test_mask_card_keeps_last_four():
    assert mask_card("4242424242424242") == "****4242"
