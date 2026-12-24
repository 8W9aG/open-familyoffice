## In brief

- **Claim:** Holding `JNJ` when the broad trade-weighted US dollar (`DTWEXBGS`) weakens captures FX translation tailwinds on non-US healthcare revenues (`docs/tickers/JNJ.md`).
- **Rule:** Weekly, hold `JNJ` at 15% target vol when 63-bar `DTWEXBGS` return is negative and `JNJ` 126-day return is positive; else bills.
- **Result:** +3.05%/yr, Sharpe +0.207, DD −17.79%, DSR 0.827 over 5,209 days; rejected.

## Thesis

Roughly half of `JNJ`'s pharmaceutical and MedTech sales occur outside the United States, producing a `-0.128` daily correlation with `DTWEXBGS`. Filtering `JNJ` trend entries to falling-dollar windows tests whether avoiding FX translation headwinds improves net Sharpe.

## Result

From `2006-04-11` to `2026-12-23` (5,209 trading days), `jnj-dollar-defensive-regime` returned +3.05%/yr at 7.66% volatility (Sharpe +0.207, Sortino +0.286, max drawdown −17.79%, DSR 0.827), earning a `rejected` verdict. Although it achieved the tightest maximum drawdown in the 10-strategy suite (nearly half buy-and-hold's −34.58%), staying in cash 67.1% of days across 68 trades trailed buy-and-hold (+10.11%/yr, Sharpe +0.575). Post-2010 out-of-sample Sharpe reached +0.565 (vs benchmark +0.786).

## Caveats

- `DTWEXBGS` begins in 2006, limiting the test to 20 years.
- Idle-cash drag during strong-dollar bull phases forfeits dividend compounding; exposure-null fails (`p = 0.826`).
