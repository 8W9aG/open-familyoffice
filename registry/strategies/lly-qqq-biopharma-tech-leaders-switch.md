## In brief

- **Claim:** Monthly momentum switching between `LLY` and `QQQ` rotates between R&D-driven biopharma and mega-cap technology leaders (Cohen, Diether and Malloy, 2013).
- **Rule:** Monthly, hold the stronger of `LLY` or `QQQ` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +8.84%/yr, Sharpe +0.356, DD −45.29%, DSR 0.995 over 13,547 days; candidate.

## Thesis

Cohen, Diether and Malloy (2013) show equity markets underreact to sustained R&D-to-innovation productivity. Pairing `LLY` with `QQQ` tests whether monthly relative-strength rotation between healthcare and technology innovation engines captures secular growth while exiting whichever sector enters a multi-year drawdown (such as tech in 2000–2002 or pharma in 2001–2009).

## Result

From `1973-04-03` to `2026-12-24` (13,547 trading days), `lly-qqq-biopharma-tech-leaders-switch` returned +8.84%/yr at 13.94% volatility (Sharpe +0.356, Sortino +0.512, max drawdown −45.29%, DSR 0.995), earning a `candidate` verdict. It failed StepM and excess-over-benchmark checks. Across 37 trades (74.1% time in market), it cut maximum drawdown by 23.0 percentage points versus equal-weight `{LLY, QQQ}` (−45.29% vs. −68.24%) while trailing equal weight in CAGR (+8.84% vs. +13.40%) and Sharpe (+0.356 vs. +0.445). Post-2009 out-of-sample Sharpe was +0.999 vs. +1.263.

## Caveats

- Before `QQQ` listed in March 1999, the rule held `LLY` or three-month Treasury bills alone.
- Both assets are long-duration growth leaders whose drawdowns can overlap during broad interest-rate shocks.
