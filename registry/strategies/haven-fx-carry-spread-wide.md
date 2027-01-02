# Carry between the franc and the yen only when the rate gap is wide

Draw `draw-0102074438`: a revise draw for `haven-fx-carry-spread`, a monthly strategy in the fx market. This is a new trial in the `haven-fx-carry-spread` family, not a replacement of the original unit. This thesis was committed before any spec or backtest was run.

## The claim

In `haven-fx-carry-spread`, holding the higher-rate haven of the Swiss franc and the Japanese yen long and the other short at all times lost to three-month Treasury bills (Sharpe -0.20, return +0.5% a year against bills' +1.8%, max drawdown 36.9%). Requiring the absolute gap between the Swiss and Japanese three-month interbank rates to be at least 1.0 percentage point—and holding three-month Treasury bills whenever the gap is narrower—avoids the low-carry zero-lower-bound years and earns a positive excess return over bills with a smaller maximum drawdown than the parent.

## The mechanism

- **What failed in the parent.** `haven-fx-carry-spread` was always invested in equal long/short halves of `CHFUSD` and `JPYUSD`, even when both Switzerland and Japan sat near or below zero rates (2009 to 2022). During that stretch, the rate gap was only a few tenths of a percentage point, so half the book earned roughly 0.2% to 0.4% a year in carry while bearing 5% to 6% annualised spot volatility and central-bank regime shifts (including the Swiss National Bank's 2015 floor removal).
- **Why a minimum spread should help.** Carry traders and reserve hedgers only have an incentive to fund in one haven and lend in the other when the interest-rate differential is large enough to matter relative to spot volatility and transaction costs. When both currencies sit at the zero lower bound, the carry incentive vanishes and the cross is driven by policy surprises and relative safe-haven flows rather than carry. Requiring at least a 1.0 percentage point rate gap (at least 0.5% a year of carry on the half-and-half book) keeps the strategy in three-month Treasury bills when carry is negligible and deploys capital only when the rate differential is meaningful.
- **Who loses.** Hedgers and reserve managers who hold the lower-yielding haven for safety even when its rate lags the other haven by at least a full percentage point.
- **Why it may still fail.** Even with a wide rate gap, a single currency pair offers very few independent macro cycles over 23 years, and a sharp flight-to-safety divergence between the yen and the franc can still overwhelm a 1% to 2% rate gap.

## The sources

- Koijen, Moskowitz, Pedersen and Vrugt (2018), "Carry" (`docs/literature/carry.md`). The working paper's currency carry sample ends on 30 September 2012 and was published in 2018. The spec sets `sample_end: 2012-09-30` and `published: 2018`, matching the parent, so the span after September 2012 is out of sample.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Carry Trades and Global Foreign Exchange Volatility" (`docs/literature/carry-fx-volatility.md`), which documents the common FX-volatility risk that pairing two havens aims to cancel.

No web search was used. Both sources are already reviewed in `docs/literature/`.

## What the dependency graph says

The report on [USDCHF](../../docs/tickers/USDCHF.md) finds no usable edge into that pair in the latest build. `CHFUSD` and `JPYUSD` have no ticker reports. This rule uses no dependency-graph edge.

## The exact rule

- **Tickers:** `CHFUSD` and `JPYUSD`.
- **Datasets:** FRED's three-month interbank rates for Switzerland (`IR3TIB01CHM156N`) and Japan (`IR3TIB01JPM156N`), read point-in-time as known at each bar.
- **Rebalance:** monthly, on daily bars.
- **Gate (`when`):** active only when `|IR3TIB01CHM156N - IR3TIB01JPM156N| >= min_spread` with `min_spread` = `1.0` percentage point (`difference(series(fred.IR3TIB01CHM156N), series(fred.IR3TIB01JPM156N)) >= $min_spread or difference(series(fred.IR3TIB01JPM156N), series(fred.IR3TIB01CHM156N)) >= $min_spread`). Otherwise hold three-month Treasury bills (`cash`).
- **Score:** `carry`, the currency's three-month interbank rate less the US rate as known at the bar.
- **Sizing:** `side: long_short`, `top: 1`, equal weights (half the book long the higher-carry haven and half short the lower-carry haven when the gate is open).
- **Benchmark:** `cash` (three-month Treasury bills).
- **Family:** `haven-fx-carry-spread` (second trial in the family).
- **Parameters:** `top: 1` (carried from parent) and `min_spread: 1.0` (100 bps, chosen before any test with no search).

## The result expected, and what refutes it

Expected: staying in bills during the narrow-spread zero-lower-bound years cuts the parent's 36.9% maximum drawdown substantially and raises the net Sharpe ratio above both the parent (-0.20) and zero.

Refuted if the net Sharpe ratio over bills is at or below zero, if the maximum drawdown is not smaller than the parent's 36.9%, or if the harness rejects the rule.
