# FinTechCo code review rules

Apply these on every review, in addition to normal correctness checks. Treat a violation as a blocking finding.

1. **Decimal-only money.** No `float`, `round()` or float division on currency amounts anywhere in `payments/`. Amounts are integer cents or `decimal.Decimal`, and conversions use `Decimal(str(x))` with explicit `ROUND_HALF_UP` quantization.
2. **No PAN or account numbers in logs, errors or API responses.** Only the last four digits, via `mask_card()`.
3. **State-changing endpoints must be idempotent.** Any POST that moves money must accept an `Idempotency-Key` header and return the original result for a repeated key.
4. **Every behaviour change ships with a test.** A fix without a test that fails before the fix is incomplete.
