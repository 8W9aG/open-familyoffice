# TSM short-term weekly post-drop reversion

## In brief

- **Claim:** Buying `TSM` after sharp 5-day drops below −5% inside a positive 200-day trend harvests its negative lag-1 autocorrelation and positive skew.
- **Rule:** Weekly, hold `TSM` scaled to 15% volatility when its 200-day return is positive and its trailing 5-day return is below −5%, else Treasury bills.
- **Result:** +2.01%/yr, Sharpe −0.005, DD −16.98%, DSR 0.488 over 7,143 days; rejected.

## The claim and mechanism

Unlike negatively skewed US mega-caps, `TSM` exhibits −0.038 lag-1 daily return autocorrelation and +0.58 positive skew (`docs/tickers/TSM.md`). Following Lehmann (1990), this rule tests whether buying sharp 5-day dips inside a rising trend captures mean reversion.

## Results (1998-08-04 to 2026-12-24, 7,143 days)

| Metric | Net strategy | Buy-and-hold |
| --- | ---: | ---: |
| Annualized return | +2.01% | +19.81% |
| Annualized volatility | 4.59% | 43.67% |
| Net Sharpe | −0.005 | +0.608 |
| Net Sortino | −0.008 | — |
| Max drawdown | −16.98% | −84.63% |
| Trades / Time in market | 91 / 6.8% | — |
| DSR / StepM | 0.4884 / Failed | — |
| Post-1986 OOS Sharpe | +0.463 | +0.660 |

## Caveats

- **Refuted:** `TSM`'s negative daily autocorrelation reflects 1-day ADR time-zone bounce rather than a 5-day weekly reversal edge. Across 91 trades (6.8% time in market), the rule returned +2.01%/yr (below Treasury bills, Sharpe −0.005) and ended rejected.
