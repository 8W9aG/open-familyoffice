## In brief

- **Claim:** Buying short-term pullbacks in `SOXX` inside a 200-day uptrend captures ETF-arbitrage mean reversion (Ben-David, Franzoni and Moussawi, 2018).
- **Rule:** Daily, hold `SOXX` at 20% target vol when 5-day `SOXX` return is negative and 200-day return is positive; else bills.
- **Result:** +5.26%/yr, Sharpe +0.377, DD −25.66%, DSR 0.969 over 6,198 days; candidate.

## Thesis

Ben-David, Franzoni, and Moussawi (2018) show that ETF arbitrage propagates non-fundamental liquidity shocks and induces negative short-horizon autocorrelation, which appears in `SOXX`'s −0.057 lag-1 autocorrelation. Buying five-day dips only when `SOXX`'s 200-day trend is positive tests whether short-term reversal survives `SOXX`'s 1-bp spread and UK tax.

## Result

From `2002-05-08` to `2026-12-23` (6,198 trading days), `soxx-lag1-etf-reversion` returned +5.26%/yr at 11.67% volatility (Sharpe +0.377, max drawdown −25.66%, DSR 0.969), clearing DSR as a `candidate`. Out of sample after 2015, Sharpe surged to +0.920 — the highest post-sample Sharpe of all ten strategies. It stayed invested only 28.2% of days and cut maximum drawdown by 41.2 percentage points versus buy-and-hold (+14.19%/yr, Sharpe +0.549, max drawdown −66.87%), though full-sample Sharpe trailed buy-and-hold and failed StepM.

## Caveats

- Daily switching generates higher turnover and taxable realizations than weekly or monthly rules, eroding net return even with `SOXX`'s 1-bp spread.
- Its post-2015 surge (+0.920 Sharpe) aligns with higher modern ETF ownership, but full-sample performance still sits behind passive `SOXX`.
