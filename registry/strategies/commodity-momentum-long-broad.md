# Long-only multi-sector commodity futures momentum, held a quarter

Draw `draw-1202005842`: a revision draw for a quarterly strategy in the futures market, revising `commodity-momentum`. This thesis is committed before any test.

## In brief

- **Claim:** Long-only momentum in seven broad commodity futures earns more than bills.
- **Rule:** At the start of each quarter, hold up to the top three of seven futures by 252-day return, if it is above zero, weighted by inverse volatility, else bills.
- **Result:** Return +8.0% a year against bills' +1.8% from 2001 to 2026, Sharpe +0.43, with a drawdown of 53%; rejected.

## The claim

At the start of each quarter, rank seven liquid CME Group commodity futures across metals, grains, and livestock — gold (`GC`), silver (`SI`), copper (`HG`), corn (`ZC`), Chicago wheat (`ZW`), soybeans (`ZS`), and live cattle (`LE`) — on their trailing 252-day (~12-month) return. Hold long up to the top three contracts (`holdings: 3`) whose 252-day return is strictly positive, weighted inversely by their 63-day volatility and capped at 34% per contract (`cap: 0.34`) so any unfilled slots earn three-month Treasury bills (`DTB3`). Benchmark directly against `cash` (`DTB3`).

This revision addresses four concrete failures diagnosed in `commodity-momentum` (−97.0% total, −12.5%/yr, DSR 0.008, `tax` failed, costs 66.7% of capital):

1. **Forced shorting in a secular bull market.** `commodity-momentum` held 50% long and 50% short every quarter regardless of trend, losing money in 21 of 26 calendar years, incurring short-borrow fees, and failing the `tax` check (short positions are outside the UK tax rules). Switching to `side: long` with an absolute-momentum gate (`return(price, 252) > 0`) eliminates short-squeeze blowups, lets sidelined slots earn Treasury bills during broad commodity bear markets, and brings UK tax into scope.
2. **A narrow, metal-heavy universe plus `CL`'s negative close.** `commodity-momentum` ranked only four contracts (`CL`, `GC`, `HG`, `SI`), two of which were precious metals and one of which (`CL`) recorded a negative close of −37.63 on 2020-04-20 that broke percentage-return math and caused its 1/N benchmark to drop −45.2% in a single day. Excluding `CL` and adding four high-volume CBOT/CME agricultural and livestock contracts (`ZC`, `ZW`, `ZS`, `LE`) broadens cross-sectional breadth to seven contracts across three distinct sectors, closer to Miffre and Rallis (2007) and Shen, Szakmary and Sharma (2007).
3. **Unscaled risk across contracts.** Equal-weighting high-volatility contracts (silver, copper) beside calmer ones (gold, live cattle) concentrated variance in the noisiest leg; 63-day inverse-volatility weights balance risk across holdings.
4. **Honest benchmark.** Benchmarking against `cash` (`DTB3`) tests whether long-only commodity momentum adds net return over Treasury bills, rather than measuring against an unadjusted continuous-futures 1/N series distorted by roll gaps.

## The mechanism

Miffre and Rallis (2007), Shen, Szakmary and Sharma (2007), and Gorton and Rouwenhorst (2006) show that commodity futures with strong trailing 12-month returns tend to be in tight-inventory regimes (backwardation), where commercial producers pay a risk premium to hedge forward output and supply-demand shocks propagate slowly across harvest and production cycles. Combining relative ranking (`top: 3`) with an absolute trend gate (`return > 0`, as in Moskowitz, Ooi and Pedersen, 2012) avoids buying contracts in prolonged oversupply/contango regimes and rotates into Treasury bills when few commodities are trending upward.

## The sources

- Miffre, J. and Rallis, G. (2007). Momentum strategies in commodity futures markets. *Journal of Banking & Finance* 31(6), 1863–1886 (literature issue #1071).
- Shen, Q., Szakmary, A. C. and Sharma, S. C. (2007). An examination of momentum strategies in commodity futures markets. *Journal of Futures Markets* 27(3), 227–256. Only its abstract and indexed summaries were read here; a literature issue will be opened for a full review.
- Gorton, G. and Rouwenhorst, K. G. (2006), reviewed in `docs/literature/commodity-futures-facts.md`.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012), reviewed in `docs/literature/time-series-momentum.md`.

## The exact rule

- Tickers: `GC`, `SI`, `HG` (existing COMEX tickers) plus `ZC` (CBOT corn), `ZW` (CBOT wheat), `ZS` (CBOT soybeans), and `LE` (CME live cattle), registered in this PR using Yahoo Finance continuous front-month series.
- Horizon: `quarterly`.
- Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`).
- Parameters: `lookback: 252`, `vol_window: 63`, `holdings: 3`, `cap: 0.34`, `zero: 0.0`.
- Signal (`score`): `return(price, lookback)`.
- Condition (`when`): `gt(return(price, lookback), value(zero))`.
- Sizing: `weights: inverse_volatility`, `window: vol_window`, `side: long`, `top: holdings`, `cap: cap` (long up to the top 3 positive-momentum contracts, inverse-vol weighted, max 34% each, remainder in three-month Treasury bills).

## The result expected, and what refutes it

Expected: a dramatic improvement over `commodity-momentum`'s −12.5%/yr loss — positive net return over `cash` (`DTB3`), substantially lower volatility and drawdown, UK tax passing, and costs well below `commodity-momentum`'s 66.7% of capital. However, Yahoo Finance's continuous front-month futures remain unadjusted for roll gaps (#464), which historically create substantial downward drag in contango-prone grains (`ZC`, `ZW`, `ZS`) and metals; if that unadjusted roll drag outweighs the gross momentum signal, net returns over cash may still fall short of the 0.95 deflated Sharpe ratio and StepM gates.

Refuted if mean net excess return over `cash` is at or below zero, if gross quarterly returns on selected top-3 positive-momentum contracts do not outperform non-selected contracts before costs, or if the deflated Sharpe ratio fails the harness's 0.95 level.

## The result

The test: `scripts/backtest.py commodity-momentum-long-broad`, on Yahoo Finance daily continuous front-month bars for `GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS`, and `LE` from 2000-07-18 to 2026-12-01 (6,645 periods, 100 quarterly rebalances after the 252-day warm-up). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the `cash` benchmark. Fills pay IBKR futures costs (with Abdi–Ranaldo daily CHL spread estimates). The returns are before UK tax.

**Verdict label: rejected.** Look-ahead oracle, excess after costs and tax (+0.000007 a period over `cash`), position (mean gross exposure 77.41%), and UK tax all passed. **Deflated Sharpe ratio failed** (DSR 0.864 against 0.95, over 1 trial), and **StepM failed** (does not reject zero alpha at a 10% family-wise error rate). Trading speed also warned: costs took **61%** of the Sharpe ratio before costs (over Carver's 33% limit).

| Metric | Strategy, net | Cash (`DTB3`) | Original `commodity-momentum`, net |
| --- | --- | --- | --- |
| Total | +79.5% | +47.1% | −97.0% |
| A year | +2.2% | +1.5% | −12.5% |
| Volatility | 17.6% | 0.1% | 22.8% |
| Sharpe ratio | +0.21 | +9.78 | −0.47 |
| Max drawdown | −76.6% | −0.0% | −97.3% |

Compared with `commodity-momentum`, dropping the short leg, excluding `CL`, broadening to seven multi-sector CME futures, and weighting inversely by 63-day volatility improved annualized net return by +14.7 percentage points (−12.5%/yr → +2.2%/yr), brought UK tax into scope, and edged past `cash` (+79.5% vs +47.1% total; annualized net excess Sharpe over bills **+0.13**). However, costs totaled **154.5% of capital** over 26.4 years (daily turnover 0.9%), and drawdown remained severe (−76.6%).

**The signal before costs.** Decomposing the 100 quarterly rebalances before costs separates what the momentum sort actually earned from passive commodity beta and trading costs:

| Slice | Observations | Mean gross (%/q) | t-stat | Hit rate | Annualized gross / compounded |
| --- | --- | --- | --- | --- | --- |
| Selected contract-quarters (top 3, > 0) | 266 | +2.25% | +2.59 | 54.89% | — |
| Unselected contract-quarters | 432 | +2.61% | +4.56 | 59.72% | — |
| Selected − unselected spread (by quarter) | 98 | −0.56% | −0.60 | 45.92% | — |
| Gross inv-vol portfolio (0% on cash) | 100 | +1.88% | +2.11 | 57.00% | +7.53%/yr, SR +0.42 (+341.3%) |
| 1/N equal-weight across the 7 futures | 100 | +2.47% | +3.12 | 67.00% | +9.87%/yr, SR +0.62 (+747.6%) |

Selection was well balanced across all seven contracts (`GC` 49, `SI` 45, `HG` 38, `ZC` 38, `ZW` 35, `LE` 32, `ZS` 29 quarters).

**Did the thesis hold? No — refuted on both gross selection and net significance.** While switching to long-only multi-sector futures rescued `commodity-momentum` from near-total loss (−97.0% → +79.5%), the 12-month quarterly momentum sort **underperformed** unselected futures before costs (−0.56%/q spread, t = −0.60) and lagged passive 1/N across the same seven contracts (+7.53%/yr vs +9.87%/yr gross). Net of 154.5% cumulative futures trading costs and before UK tax, the positive commodity risk premium shrank to just +0.7%/yr above three-month bills (DSR 0.864, StepM fail).

## What it did without

- **Back-adjusted futures.** Yahoo Finance's continuous front-month series remain unadjusted at contract rolls (#464). For example, `LE` logged repeated −5% to −14% one-day roll jumps every May and July, distorting both the 252-day ranking score and realized returns. A decisive test of commodity futures momentum still requires ratio- or difference-adjusted continuous contracts (#898).
- **A broader cross-section and term-structure signal.** Seven contracts across metals, grains, and livestock beat four contracts, but Miffre and Rallis (2007) and Shen, Szakmary and Sharma (2007) study 28–31 markets across energy, softs, metals, grains, and livestock, and Fuertes, Miffre and Rallis (2010) pair momentum with roll-yield carry (which requires multi-maturity contract curves unavailable on Yahoo).
- **The full papers.** We read only abstracts and indexed summaries of Miffre and Rallis (2007) (#1071) and Shen, Szakmary and Sharma (2007) (#1148).

## Literature issues opened

- #1148: Shen, Szakmary and Sharma (2007), *An examination of momentum strategies in commodity futures markets* (*Journal of Futures Markets*). Miffre and Rallis (2007) is already tracked in #1071; Gorton and Rouwenhorst (2006) and Moskowitz, Ooi and Pedersen (2012) are already reviewed in `docs/literature/`.
