"""Money helpers shared by the refunds API and the ledger."""

from decimal import Decimal

CENT = Decimal("0.01")


def to_cents(amount: Decimal) -> int:
    """Convert an exact dollar amount into integer cents."""
    if amount != amount.quantize(CENT):
        raise ValueError("amount has fractional cents")
    return int(amount * 100)


def cents_to_dollars(cents: int) -> Decimal:
    """Convert integer cents into an exact dollar amount."""
    return (Decimal(cents) / 100).quantize(CENT)


def format_usd(cents: int) -> str:
    """Format integer cents as a US dollar string, e.g. 1015 -> "$10.15"."""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}${cents // 100:,}.{cents % 100:02d}"


def mask_card(card_number: str) -> str:
    """Mask a card number for logs, keeping only the last four digits."""
    return f"****{card_number[-4:]}"
