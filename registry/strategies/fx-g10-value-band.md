# G10 multi-currency five-year FX value with a nonlinear threshold band

Draw `draw-1202125627`: a revise draw for a quarterly strategy in the FX market, revising `eurusd-real-value-band` (trial 4 in the `fx-five-year-value` family). All prior family members (`fx-five-year-value`, `eurusd-real-value`, and `eurusd-real-value-band`) remain published unchanged. This thesis is committed before any test.

## What failed in `eurusd-real-value-band`

Trial 3 (`eurusd-real-value-band`) added a ±10% nonlinear purchasing-power-parity (PPP) threshold band to `eurusd-real-value` on `EURUSD` alone. The band worked strongly in the right direction: net Sharpe doubled (+0.14 → +0.28), cumulative net return nearly doubled (+19.8% → +36.7%), max drawdown shrank (−32.8% → −19.1%), trading costs stayed low (10.2% of capital / 23% of gross Sharpe, passing `trading speed`), and outer-tail `EURUSD` quarters (`score > +10%`) delivered **+0.69%/quarter spot reversion (+2.74%/yr, 61.9% win rate)** vs −0.05%/quarter inside `[0, +10%]`.

Yet `eurusd-real-value-band` was still `rejected` (DSR 0.811 over 3 family trials, StepM fail, mean excess over cash −0.000011/period) for one central structural reason explicitly flagged in its own write-up:

- **Single-pair concentration and persistent negative EUR–USD carry.** Over 23 years, `EURUSD` breached ±10% in only 21 active quarters — all on the long-euro side during low-Eurozone-rate regimes (2015–2017, 2022–2024), where adverse EUR–USD short-rate carry (−0.32%/quarter) ate nearly half the gross spot reversion and left too few independent PPP-reversion episodes to clear cash or statistical significance.

## The claim

Expand the ±10% nonlinear five-year FX value threshold band from `EURUSD` alone to **all seven major G10 US-dollar currency pairs now registered with quoted spreads (1–3 bps) and FRED OECD short-rate carry**: `EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, and `USDCHF`.

At the start of each quarter, compute each pair's negative trailing five-year (1,260-day) spot return (`score = -return(price, 1260)`). Trade only pairs whose five-year misalignment exceeds `±10%` (`score > 0.10` or `score < -0.10`): go long pairs whose base currency fell more than 10% over five years, short pairs whose base currency rose more than 10%, and hold three-month Treasury bills (`DTB3`) inside the `[−10%, +10%]` band of inaction. Weight active pairs inversely by their trailing 252-day volatility (`vol_window: 252`) with a `25%` per-pair cap (`cap: 0.25`) so isolated single-pair misalignments do not concentrate 100% of capital into one currency and idle slots earn `DTB3`. Benchmark directly against `cash` (`DTB3`).

Because each pair is evaluated on its own five-year change, the sign rule works symmetrically across both `XXX/USD` (`EURUSD`, `GBPUSD`, `AUDUSD`, `NZDUSD`) and `USD/YYY` (`USDJPY`, `USDCAD`, `USDCHF`) quote conventions. Diversifying across seven G10 pairs multiplies independent extreme-value episodes across both higher-yielding (`AUD`, `NZD`, `GBP`, `CAD`) and lower-yielding (`EUR`, `CHF`, `JPY`) currencies, diluting single-pair adverse carry cycles while keeping low quarterly turnover and 1–3 bp quoted spreads.

## The mechanism

Asness, Moskowitz and Pedersen (2013) show that currency value — buying currencies that have depreciated substantially over the prior five years and selling currencies that have appreciated — earns a positive long-run risk premium across a diversified G10 cross-section (Sharpe ratio ~0.44 gross across 10 currencies), driven by real-exchange-rate mean reversion toward purchasing power parity and macroeconomic risk premia. Taylor, Peel and Sarno (2001) further establish that real-exchange-rate adjustment is strongly nonlinear: small misalignments inside a transaction-cost and uncertainty band behave close to a random walk, whereas large (>10%) misalignments revert significantly faster.

On a single pair (`EURUSD`), idiosyncratic monetary-policy divergences can pin the currency cheap with negative carry for years. Across seven G10 pairs, multi-year misalignments arise across distinct monetary and commodity cycles (commodity currencies `AUD`/`NZD`/`CAD`, European currencies `EUR`/`GBP`/`CHF`, and funding currency `JPY`), allowing positive-carry value episodes (such as buying cheap `AUD`, `NZD`, or `GBP`, or buying cheap `USD` against stretched low-rate currencies) to offset negative-carry episodes while 252-day inverse-volatility weights and a 25% cap equalize risk across pairs.

Because the rule grammar cannot yet attach per-ticker foreign CPI series across a multi-pair basket (#1188), this revision uses the five-year nominal spot change across all seven G10 economies — where inflation differentials among G10 central banks are small relative to 15%–40% five-year spot swings (with Japan's chronic lower inflation the main exception, which will be examined explicitly in the per-pair decomposition).

Those who pay the premium are momentum chasers, pro-cyclical capital flows, and corporate hedgers who extrapolate multi-year exchange-rate trends past purchasing-power equilibrium.

## The sources

- `fx-five-year-value`, `eurusd-real-value`, and `eurusd-real-value-band` (this registry): trials 1–3 in family `fx-five-year-value`, showing that ±10% threshold banding doubled `EURUSD` net Sharpe (+0.14 → +0.28) and cut drawdown (−32.8% → −19.1%), while single-pair breadth and adverse EUR–USD carry prevented clearing `cash`.
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985 (reviewed in `docs/literature/value-momentum-everywhere.md`).
- Taylor, M. P., Peel, D. A. and Sarno, L. (2001). Nonlinear mean-reversion in real exchange rates: toward a solution to the purchasing power parity puzzles. *International Economic Review* 42(4), 1015–1042 (literature issue #1241).
- All parameters (`window: 1260`, `upper_band: 0.10`, `lower_band: -0.10`) carry over directly from `eurusd-real-value-band`; `vol_window: 252` and `cap: 0.25` are standard risk-balancing defaults fixed before testing.

## The exact rule

- Tickers: `[EURUSD, USDJPY, GBPUSD, AUDUSD, NZDUSD, USDCAD, USDCHF]` (all seven G10 USD pairs in the registry, daily bars from Yahoo Finance with 1–3 bp quoted spreads and FRED OECD 3-month base-minus-quote carry).
- Horizon: `quarterly`.
- Family: `fx-five-year-value` (trial 4 in the family, so DSR counts all 4 trials; #1217).
- Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`).
- Parameters: `window: 1260`, `vol_window: 252`, `zero: 0`, `upper_band: 0.10`, `lower_band: -0.10`, `cap: 0.25`.
- Signal (`score`): `difference(value(zero), return(price, window))` (negative trailing 1,260-day spot return).
- Condition (`when`): `score > upper_band or score < lower_band` (trade only when 5-year spot change exceeds ±10%).
- Sizing: `weights: inverse_volatility`, `window: 252`, `side: sign`, `cap: 0.25` (unallocated capital earns `DTB3`).

## The result expected, and what refutes it

Expected: substantially more active outer-band pair-quarters across the seven G10 currencies than `eurusd-real-value-band`'s 21 `EURUSD` quarters; higher net Sharpe ratio and higher net annualized return than `eurusd-real-value-band` (+0.28 Sharpe, +1.4%/yr) and positive net excess return over `cash` (`DTB3`); low trading costs well inside Carver's one-third limit (`trading speed` pass); outer-band (`|score| > 10%`) pair-quarters outperforming inner-band (`|score| <= 10%`) pair-quarters before costs; and higher DSR across all 4 family trials toward the 0.95 threshold.

Refuted if mean excess return over `cash` after costs is at or below zero, if DSR over all 4 family trials stays below 0.95, if StepM fails to reject zero alpha, if outer-band (`|score| > 10%`) G10 pair-quarters fail to earn positive spot-plus-carry returns or underperform inner-band quarters before costs, or if persistent carry drag (especially shorting `USDJPY` against Japan's zero-rate regime) still swamps spot PPP reversion across the seven-pair basket.
