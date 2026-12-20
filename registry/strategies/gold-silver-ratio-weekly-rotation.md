# Gold or silver by the gold-to-silver ratio, weekly

Draw `draw-1220031648`: an explore draw for a weekly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** The gold-to-silver ratio returns to its one-year mean, so holding the cheaper metal beats holding both.
- **Rule:** Each week, hold SLV when GLD/SLV is above its 252-day mean, else GLD.
- **Result:** Sharpe +0.31 against buy and hold's +0.35 from 2007 to 2026, with a drawdown of 62% against 59%; rejected.

## The claim

The gold-to-silver price ratio returns toward its mean over months. So a fund that holds silver (SLV) while the ratio is above its one-year mean, and gold (GLD) while it is below, earns more than holding the two in equal halves.

## The mechanism

Gold and silver are both monetary metals, and both are priced by the same buyers of a store of value. But silver has a larger industrial share and about 1.5 times gold's volatility. In a flight to safety, gold rises first and silver lags, so the ratio goes up. When the fear eases, or when industrial demand recovers, silver catches up and the ratio comes back. The buyer who loses is the one who chases the metal that has just done best: a holder who sells silver after a fall in the ratio's favour of gold, or who buys silver at the top of a silver rally.

The hourly units `gold-silver-ratio-hourly-close-at-mean` and `gold-silver-ratio-hourly-formation-gate` trade a stretch of the ratio over about four weeks, long one metal and short the other. This unit is different in three ways. It reads the ratio over one year, not four weeks. It holds one metal long and never sells short, so it pays no borrow and keeps the metals' own return. And it acts once a week, so its costs are smaller.

## The sources

No paper is the main source. The idea is the practitioners' old rule of thumb that a high gold-to-silver ratio makes silver cheap. No source in `docs/literature/` states it with a sample end or a date of publication, so the spec sets no `source`, and the harness has no out-of-sample split by date.

## What the dependency graph says

The GLD report (`docs/tickers/GLD.md`, data_through 2026-12-10, section 4) says that the latest build has no usable edge into `GLD`. The draw suggests the edge `yahoo-finance/NQ=F -> yahoo-finance/SLV` (lag 1 day, sign +1), which `slv-follows-nasdaq-futures-weekly` already uses. This rule uses no edge of the graph.

## The exact rule

- Tickers: GLD and SLV, prices with distributions reinvested (neither pays one).
- At the start of each week, compute the ratio r = GLD / SLV on each of the last 252 trading days, and its z-score z = (r today − mean of r) / standard deviation of r, over those 252 days.
- Score: on SLV, the z-score of GLD/SLV − 1, which is z. On GLD, the z-score of 1 − GLD/SLV, which is −z. The score of each ticker is its own expression, as in the hourly units.
- Hold the one ticker with the higher score, at full weight: SLV when z > 0, GLD when z < 0.
- Parameters: `window: 252`, `holdings: 1`. One trial: no other window is tried.
- Benchmark: the harness's default, GLD and SLV held long in equal halves.

## The result expected, and what refutes it

Expected: a Sharpe ratio above the benchmark's, with a drawdown not much greater than the benchmark's. Silver is held about half the time, so the volatility is between gold's and silver's.

Refuted if the Sharpe is not above the benchmark's over the whole sample from 2006, when SLV started. It is also refuted if the excess comes only from one span, such as silver's rise in 2010 or 2025, and the rule lags the benchmark in the other years.

## The result

`scripts/backtest.py gold-silver-ratio-weekly-rotation` ran from 2007-05-08 (the first week with 252 days of the ratio) to 2026-12-18, 4,937 days, as one trial. The record is `backtests/gold-silver-ratio-weekly-rotation.json`.

| | a year | Sharpe | maximum drawdown |
|---|---|---|---|
| the rule, net | +6.2% | +0.31 | −62.5% |
| GLD and SLV held in equal halves | +7.4% | +0.35 | −58.8% |

The verdict is **rejected**. The rule's Sharpe is below the benchmark's, so its excess after costs and tax is negative. The deflated Sharpe ratio is 0.91 against the level of 0.95, and the drawdown is over the cap of 50%. It turned over 3% of capital a day on average: a switch between the metals each few weeks.

The thesis did not hold. The rule beat the benchmark in 9 of 20 calendar years. It led in 2009, 2012, 2019, 2023 and 2024, and lagged most in 2010 (+37% against +54%) and 2025 (+71% against +102%). Those two years are silver's large rallies, when the ratio fell far below its mean and the rule held gold. So over one year the ratio trended more than it reverted: a falling ratio kept falling, and the rule held the metal that lagged. That is the reverse of the mechanism. The spec sets no `source`, so there is no after-the-source check.

## What it did without

- SLV starts in April 2006, so the sample has about 20 years and only a few long swings of the ratio. The ratio itself goes back to the 1960s in the London fixing prices, but no registered dataset holds them.
- One window, 252 days, was tested. No other window was tried, so the result is not a search.

## Literature issues opened

None. The thesis cites no paper, and the unattended run did not search for one.
