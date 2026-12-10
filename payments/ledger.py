"""In-memory ledger of refunds. Stands in for the real ledger service."""

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

from payments.money import cents_to_dollars


@dataclass
class LedgerEntry:
    entry_id: str
    order_id: str
    amount_cents: int
    kind: str
    created_at: datetime


class Ledger:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.entries: list[LedgerEntry] = []
        # Running total of refunds in cents, used by the settlement report.
        self.refunded_total_cents = 0

    def record_refund(self, order_id: str, amount_cents: int) -> LedgerEntry:
        entry = LedgerEntry(
            entry_id=f"ref_{uuid4().hex[:12]}",
            order_id=order_id,
            amount_cents=amount_cents,
            kind="refund",
            created_at=datetime.now(timezone.utc),
        )
        self.entries.append(entry)
        self.refunded_total_cents += amount_cents
        return entry

    def refunded_cents(self, order_id: str) -> int:
        return sum(e.amount_cents for e in self.entries if e.order_id == order_id)

    def reconcile(self) -> Decimal:
        """Total refunded today, in dollars, for the daily settlement report."""
        return cents_to_dollars(self.refunded_total_cents)


ledger = Ledger()
