# Follow the Swiss franc's annual trend each week

## In brief

- **Claim:** Exporters’ hedges may sustain trends in the Swiss franc.
- **Rule:** Each week, go long CHFUSD after a gain over 252 bars and short after a loss.
- **Result:** From 2004 to 2026 the rule lost 2.12% a year against a gain of 1.85% for bills, with a 61.0% drawdown; rejected.

## Thesis

Swiss exporters can spread their dollar sales over successive hedging cycles.
When dollar receipts rise, those sales could keep lifting the franc for months.
When receipts fall, reduced sales could let it weaken. Firms that value
certainty over price may pay trend followers to take the other side.

[Moskowitz, Ooi and Pedersen (2012)](../../docs/literature/time-series-momentum.md)
study 58 contracts through December 2009, without specifying a final day.
The paper appeared online on 11 December 2011. They use annual excess returns
and monthly positions scaled by volatility. This test isolates one currency,
uses spot for direction and keeps the position size fixed. The CHFUSD page
shows no usable edge in the latest graph and has no research report.
The rule uses no graph edge.

## Rule and prediction

Each week, buy CHFUSD if its close rose over 252 daily bars, sell it short
if it fell and hold bills on a tie. Use the full allocation in either direction.
I expect positive mean excess return over bills after spreads and carry,
both overall and after 2009. A nonpositive mean in either window refutes the claim.

## Result

The harness rejected the rule over 5,800 daily bars from 7 September 2004
to 30 December 2026. The net Sharpe ratio was −0.33 and the deflated
Sharpe probability was 5.74%. The rule lost 38.8% in total.
It trailed bills by an average of 1.07 basis points per bar through 2009
and by 1.41 over the following 4,420 bars. Both windows refute the prediction.

Spot prices cannot identify exporter flows. The test measures the return
to following price direction and leaves the proposed mechanism untested.
The repository already reviews the paper, so no new literature issue was needed.
