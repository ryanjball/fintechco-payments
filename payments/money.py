"""Money helpers shared by the refunds API and the ledger."""


def to_cents(amount: float) -> int:
    """Convert a dollar amount from the API into integer cents."""
    return int(amount * 100)


def format_usd(cents: int) -> str:
    """Format integer cents as a US dollar string, e.g. 1015 -> "$10.15"."""
    sign = "-" if cents < 0 else ""
    cents = abs(cents)
    return f"{sign}${cents // 100:,}.{cents % 100:02d}"


def mask_card(card_number: str) -> str:
    """Mask a card number for logs, keeping only the last four digits."""
    return f"****{card_number[-4:]}"
