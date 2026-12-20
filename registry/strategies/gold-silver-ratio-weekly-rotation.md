# Gold or silver by the gold-to-silver ratio, weekly

Draw `draw-1220031648`: an explore draw for a weekly strategy in the commodities market. This thesis was written before any test.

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
