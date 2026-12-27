# G10 multi-currency five-year FX value with a nonlinear threshold band

Draw `draw-1202125627`: a revise draw for a quarterly strategy in the FX market, revising `eurusd-real-value-band` (trial 4 in the `fx-five-year-value` family). All prior family members (`fx-five-year-value`, `eurusd-real-value`, and `eurusd-real-value-band`) remain published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Five-year currency value works across seven G10 dollar pairs when a threshold band skips small misalignments.
- **Rule:** Each quarter, hold a pair long if its base currency fell more than 10% over five years, short if it rose more than 10%, else bills.
- **Result:** Sharpe -0.02 and +1.6% a year, against bills' +1.8% a year, from 2001 to 2026, with a drawdown of 15%; rejected.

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

## The result

The test: `scripts/backtest.py fx-g10-value-band`, on Yahoo Finance daily G10 FX closes (`EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`, #933) evaluated at the `quarterly` horizon from 1996-11-01 to 2026-12-02 (7,819 daily periods, 30.1 years), with `family: fx-five-year-value` (trial 4 in the family, #1217). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the `cash` benchmark; held FX pairs earn FRED OECD three-month base-minus-quote carry (#1081). Fills pay 1–3 bp quoted spreads plus IBKR Pro spot FX commissions (`ibkr-fx`, 0.20 bp / USD 2.00 min, #1189) and the default 0.20%/yr short-borrow fee (#554). All three sibling backtests (`fx-five-year-value`, `eurusd-real-value`, and `eurusd-real-value-band`) were refreshed under `ibkr-fx` so all four family members count 4 trials.

**Verdict label: rejected.** Look-ahead oracle, **position** (49.43% mean gross exposure, 62.14% time in market), **risk-free rate** (`DTB3`), **crisis windows** (covers LTCM/Russia, 2008 financial crisis, and 2020 Covid crash, #557), and **trading speed** (costs took **17%** of gross Sharpe, well inside Carver's one-third limit, #391) all passed. **Deflated Sharpe ratio** (**DSR 0.944** vs 0.95 over 4 family trials), **StepM** (does not reject zero alpha at a 10% family-wise error rate), and **excess after costs and tax** (**−0.000014** a period vs `cash`) failed, alongside warnings for short positions outside UK tax rules (`tax`), unregulated FX venues (#231), default borrow fee (#554), Yahoo survivorship (#231), lower tail exponent 2.38 ± 0.12 (#455), competitor (`cash`, #961), missing pre-2002 yen carry in 51 of 4,012 held `USDJPY` periods (#1081), and bad ticks (#441, #439).

| Metric | `fx-g10-value-band`, net (trial 4) | `eurusd-real-value-band`, net (trial 3) | `eurusd-real-value`, net (trial 2) | `fx-five-year-value`, net (trial 1) | Cash (`DTB3`, 1996–2026) |
| --- | --- | --- | --- | --- | --- |
| Total | +73.2% | +44.4% | +26.8% | +28.2% | +99.2% |
| A year | +1.8% | +1.6% | +1.0% | +0.8% | +2.3% |
| Volatility | 4.4% | 5.4% | 7.7% | 9.1% | 0.2% |
| Sharpe ratio | +0.44 | +0.32 | +0.17 | +0.14 | +13.56 |
| Max drawdown | −21.8% | −18.8% | −31.2% | −37.5% | −0.0% |
| Mean gross exposure | 49.4% | 34.9% | 78.0% | 83.5% | |
| Costs, a share of capital | 11.4% | 4.0% | 3.2% | 7.7% | |
| Costs' share of the Sharpe ratio | 17% | 9% | 9% | 17% | |
| DSR (over 4 family trials) | 0.944 | 0.845 | 0.617 | 0.476 | |

**Expanding to seven G10 pairs delivered the highest net Sharpe (+0.44) and DSR (0.944) in the family while keeping costs low (17% of gross Sharpe), yet the thesis was still refuted on excess return, carry drag, and live post-warmup performance:**

- **Most cumulative net gains came from sitting in `DTB3` bills during the 1996–2007 warmup period** (when only `USDJPY` was listed from 1996 while the other six pairs listed in 2003–2006 and finished 5-year warmup in 2008–2011). Once all seven pairs were active, net returns trailed three-month bills in both 2008–2016 and 2017–2026.
- **Even with `ibkr-fx` spot FX commissions (#1189) cutting costs to 11.4% of capital (17% of gross Sharpe),** adverse carry and short-side losses kept net returns half a percentage point a year below three-month Treasury bills (+1.8%/yr vs +2.3%/yr).

## Gross signal, carry, and subperiod decomposition

Separating all post-warmup quarterly pair observations before trading costs shows that adverse carry is a structural G10-wide headwind for standalone five-year FX value, not just a `EURUSD` quirk:

| Slice (before costs, quarterly G10 pairs) | Pair-quarters | Mean spot/q | Mean carry/q | Mean total/q | `t`-stat (total) | Win rate |
| --- | --- | --- | --- | --- | --- | --- |
| Outer band (`\|score\| > 10%`) | 283 | +0.19% | −0.16% (`t = −6.08`) | +0.03% | +0.11 | 49.1% |
| Inner band (`\|score\| <= 10%`, skipped) | 236 | −0.25% | −0.03% (`t = −0.97`) | −0.28% | −0.98 | 48.3% |
| Outer LONG (`score > +10%`) | 183 | — | — | +0.44% | +1.23 | 52.5% |
| Outer SHORT (`score < −10%`) | 100 | — | — | −0.71% | −1.39 | 43.0% |

Breaking the outer-band (`|score| > 10%`) quarters down pair by pair exposes where the carry drag and nominal-FX distortion concentrated:

| Pair (start) | Outer quarters (`L` / `S`) | Spot/q | Carry/q | Total/q (`t`-stat) | Win rate | Inner total/q (`n`) |
| --- | --- | --- | --- | --- | --- | --- |
| `GBPUSD` (2003-12) | 39 (`38` / `1`) | +0.66% | −0.04% | +0.62% (`+0.92`) | 59% | −0.31% (`32`) |
| `NZDUSD` (2003-12) | 38 (`25` / `13`) | +0.47% | −0.22% | +0.24% (`+0.29`) | 47% | −0.28% (`33`) |
| `USDCHF` (2003-09) | 36 (`31` / `5`) | +0.03% | +0.17% | +0.20% (`+0.28`) | 50% | +0.21% (`36`) |
| `AUDUSD` (2006-05) | 41 (`29` / `12`) | +0.17% | −0.24% | −0.07% (`−0.08`) | 44% | +1.61% (`21`) |
| `USDCAD` (2003-09) | 35 (`12` / `23`) | +0.01% | −0.10% | −0.09% (`−0.12`) | 46% | −0.94% (`37`) |
| `EURUSD` (2003-12) | 34 (`23` / `11`) | +0.13% | −0.28% | −0.15% (`−0.19`) | 56% | −0.32% (`37`) |
| `USDJPY` (1996-10) | 60 (`25` / `35`) | −0.04% | −0.31% | −0.35% (`−0.46`) | 45% | −1.04% (`40`) |

- **Adverse carry consumed 84% of G10 spot PPP reversion (`−0.16%/q`, `t = −6.08` vs `+0.19%/q` spot).** Six of the seven pairs paid negative carry on outer-band value trades — only `USDCHF` earned positive carry (+0.17%/q, buying cheap `USD` against low-rate `CHF`). Currencies that depreciate >10% over five years overwhelmingly have lower interest rates, so pure value bets systematically fight carry.
- **The ±10% nonlinear threshold band beat the inner band (+0.03%/q vs −0.28%/q, a +0.31%/q spread)** on six of the seven pairs (`AUDUSD` was the lone exception), confirming Taylor, Peel and Sarno's (2001) nonlinear filter even though the net level stayed near zero before costs.
- **Shorting nominal `USDJPY` was the largest drag (−0.35%/q across 60 quarters, 35 short).** Without CPI deflation (#1188), Japan's chronic low inflation and zero-rate regime made `USDJPY` look persistently overvalued on nominal 5-year spot moves while costing −0.31%/q in adverse carry.
- **Net subperiods vs cash (`DTB3`):**
  - **1996–2007 (11.5 yrs, mostly `DTB3` warmup):** +52.6% (+3.75%/yr, Sharpe +4.22, excess Sharpe +0.10, max DD −2.2%) vs cash +51.2% (+3.66%/yr).
  - **2008–2016 (9.3 yrs, all 7 pairs live):** −7.8% (−0.87%/yr, Sharpe −0.13, excess Sharpe −0.17, max DD −17.4%) vs cash +2.4% (+0.25%/yr).
  - **2017–2026 (10.2 yrs, all 7 pairs live):** +23.1% (+2.05%/yr, Sharpe +0.41, excess Sharpe −0.06, max DD −16.3%) vs cash +28.7% (+2.50%/yr).

## What it did without

- **Per-ticker CPI deflation (`wanted: oecd-g10-cpi`, #1188).** Using nominal 5-year spot changes misclassified low-inflation `JPY` (and `CHF`) as overvalued when real exchange-rate moves were far smaller. Recorded `oecd-g10-cpi` under `wanted` (#1039).
- **FX-native short-borrow accounting (#554).** While `ibkr-fx` (#1189) removed the stock per-share fee, FX shorts still pay a 0.20%/yr equity short-borrow fee even though shorting a currency pair is simply borrowing the base currency via the carry differential.
- **Carry conditioning.** Across four trials in `family: fx-five-year-value`, standalone five-year FX value earns modest spot reversion (+0.19%/q) that is almost entirely offset by adverse carry (−0.16%/q, `t = −6.08`). Any future FX value test should condition on carry (or pair value with carry/momentum in a multi-factor G10 FX portfolio) once #1188 is resolved.

## Literature issues opened

None new. Asness, Moskowitz & Pedersen (2013) is already reviewed in `docs/literature/value-momentum-everywhere.md`, and Taylor, Peel & Sarno (2001) is tracked in #1241.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.59% | +1.58% |
| Sharpe ratio, net | -0.018 | -0.020 |
| Maximum drawdown | -15.3% | -15.4% |
| Costs, of capital | 2.0% | 2.2% |
| Deflated Sharpe ratio | 0.099 | 0.098 |

The verdict does not change.
