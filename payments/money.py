"""Money helpers shared by the refunds API and the ledger."""

from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def to_cents(amount: Decimal) -> int:
    """Convert a dollar amount from the API into integer cents, exactly."""
    dollars = Decimal(str(amount)).quantize(CENT, rounding=ROUND_HALF_UP)
    return int(dollars * 100)


def format_usd(cents: int) -> str:
    """Format integer cents as a US dollar string, e.g. 1015 -> "$10.15"."""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}${cents // 100:,}.{cents % 100:02d}"


def mask_card(card_number: str) -> str:
    """Mask a card number for logs, keeping only the last four digits."""
    return f"****{card_number[-4:]}"
