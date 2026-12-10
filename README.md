# fintechco-payments

FinTechCo's refunds service: look up an order and issue full or partial refunds to the original card.

FastAPI on Python 3.12, managed with [uv](https://docs.astral.sh/uv/). All state is in memory.

## Run it

```sh
uv run pytest                                              # tests
uv run uvicorn payments.app:app --reload --port 8000       # dev server
```

Open http://localhost:8000 for the refunds console. The API docs are at http://localhost:8000/docs.

## Layout

| Path | What it is |
| --- | --- |
| `payments/api/refunds.py` | Orders, refunds and settlement report endpoints |
| `payments/ledger.py` | In-memory refunds ledger |
| `payments/money.py` | Money helpers |
| `web/index.html` | Refunds console page |
| `prod/` | Production tooling (change approval required) |

Engineering rules are in [CLAUDE.md](CLAUDE.md), and review rules are in [REVIEW.md](REVIEW.md).

## Demo notes

- Open tickets: PAY-139 and PAY-142 (see Issues).
- `scripts/reset-demo.sh` returns the repo to a clean `main` before each run.
- `.env` holds fake values on purpose; the demo shows that Claude Code can't read it.
