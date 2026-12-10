# FinTechCo payments: engineering rules

This is the refunds service: FastAPI, Python 3.12, managed with uv.

## Rules
- **Money is always `Decimal`.** Never use `float` or `round()` for currency. Convert at the API edge, and store integer cents or `Decimal`.
- **Never log card or account numbers.** Use `mask_card()` from `payments/money.py`.
- **Every change needs a test.** Bug fixes start with a failing test that reproduces the bug.
- **Keep changes scoped to the ticket.** API response fields and types are a contract with the settlement job and the console; don't change them.
- **Run `uv run pytest` before saying you're done.**

## How to run
- Tests: `uv run pytest`
- Dev server: `uv run uvicorn payments.app:app --reload --port 8000`, then open http://localhost:8000

## Layout
- `payments/api/refunds.py`: HTTP endpoints (orders, refunds, settlement report)
- `payments/ledger.py`: in-memory ledger
- `payments/money.py`: money helpers
- `web/index.html`: refunds console page
- `prod/`: production deploy tooling (`restart.sh`)
