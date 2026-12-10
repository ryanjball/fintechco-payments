"""In-memory ledger of refunds. Stands in for the real ledger service."""

from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import uuid4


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

    def record_refund(self, order_id: str, amount_cents: int) -> LedgerEntry:
        entry = LedgerEntry(
            entry_id=f"ref_{uuid4().hex[:12]}",
            order_id=order_id,
            amount_cents=amount_cents,
            kind="refund",
            created_at=datetime.now(timezone.utc),
        )
        self.entries.append(entry)
        return entry

    def refunded_cents(self, order_id: str) -> int:
        return sum(e.amount_cents for e in self.entries if e.order_id == order_id)

    def reconcile(self) -> int:
        """Total refunded today, in integer cents, for the daily settlement report."""
        return sum(e.amount_cents for e in self.entries)


ledger = Ledger()
