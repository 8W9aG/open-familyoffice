# Commodity sector ETF momentum, rebalanced monthly

Draw `draw-1202015352`: an explore draw for a monthly strategy in the commodities market. This thesis is committed before any test.

## In brief

- **Claim:** Commodity sector ETFs with strong 12-month returns keep rising.
- **Rule:** At the start of each month, hold up to the top two of GLD, SLV, DBB, DBA and DBE by 252-day return, if it is above zero, weighted by inverse volatility and capped at 50% each, else bills.
- **Result:** Sharpe +0.26 against the benchmark's +0.30 from 2005 to 2026, with a drawdown of 54% against 55%; rejected.

## The claim

At the start of each month, rank five regulated NYSE Arca commodity sector ETFs — gold (`GLD`), silver (`SLV`), base metals (`DBB`), agriculture (`DBA`), and energy (`DBE`) — on their trailing 252-day (~12-month) return. Hold long up to the top two sectors (`holdings: 2`) whose 252-day return is strictly positive, weighted inversely by their 63-day volatility and capped at 50% per ETF (`cap: 0.50`) so any unfilled slots earn three-month Treasury bills (`DTB3`). Benchmark against `1/N` of the five commodity sector ETFs bought and held.

Testing commodity momentum on physically backed bullion ETFs (`GLD`, `SLV`) and Optimum-Yield futures ETFs (`DBB`, `DBA`, `DBE`) removes the unadjusted front-month roll jumps (#464) that distorted Yahoo Finance's continuous futures in `commodity-momentum` and `commodity-momentum-long-broad`, brings UK tax cleanly into scope, and stays 100% on regulated venues.

## The mechanism

Bakshi, Gao and Rossi (2019), Miffre and Rallis (2007), and Shen, Szakmary and Sharma (2007) show that commodity momentum is a distinct factor alongside broad commodity market exposure and carry, priced by innovations in speculative demand and slow supply-inventory adjustments across physical markets. When a commodity sector enters a supply deficit (backwardation or macro demand boom), inventories deplete slowly over quarters and prices trend upward; when a sector enters oversupply (contango), roll decay and weak spot prices create multi-year drawdowns (such as energy and agriculture during 2011–2020).

Combining cross-sectional ranking (`top: 2` of 5 sectors) with an absolute-momentum gate (`return(price, 252) > 0`) concentrates capital in the strongest trending sectors while rotating into three-month Treasury bills during broad commodity bear markets. Inverse-volatility weighting prevents high-volatility silver (`SLV`) or energy (`DBE`) from dominating portfolio risk.

## The sources

- Bakshi, G., Gao, X. and Rossi, A. G. (2019). Understanding the sources of risk underlying the cross section of commodity returns. *Management Science* 65(2), 619–641. Only its abstract and summary findings were read here; a literature issue will be opened for a full review.
- Miffre, J. and Rallis, G. (2007). Momentum strategies in commodity futures markets. *Journal of Banking & Finance* 31(6), 1863–1886 (literature issue #1071).
- Shen, Q., Szakmary, A. C. and Sharma, S. C. (2007). An examination of momentum strategies in commodity futures markets. *Journal of Futures Markets* 27(3), 227–256 (literature issue #1148).
- Gorton, G. and Rouwenhorst, K. G. (2006), reviewed in `docs/literature/commodity-futures-facts.md`, and Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`.

## The exact rule

- Tickers: `GLD` (existing) plus `SLV` (iShares Silver Trust), `DBB` (Invesco DB Base Metals Fund), `DBA` (Invesco DB Agriculture Fund), and `DBE` (Invesco DB Energy Fund), registered in this PR on Yahoo Finance (`NYSE Arca`).
- Horizon: `monthly`.
- Parameters: `lookback: 252`, `vol_window: 63`, `holdings: 2`, `cap: 0.50`, `zero: 0.0`.
- Signal (`score`): `return(price, lookback)`.
- Condition (`when`): `gt(return(price, lookback), value(zero))`.
- Sizing: `weights: inverse_volatility`, `window: vol_window`, `side: long`, `top: holdings`, `cap: cap` (up to two positive-momentum commodity ETFs, max 50% each, remainder in three-month Treasury bills).
- Benchmark: the default, `1/N` of the five commodity sector ETFs bought and held.

## The result expected, and what refutes it

Expected: higher annualized net return, higher net Sharpe ratio, and substantially smaller maximum drawdown than `1/N` buy-and-hold across the five commodity ETFs (2007–2026), positive gross return spread between selected top-2 positive-momentum sectors and unselected sectors, passing UK tax and regulated venues, and trading costs well within Carver's one-third limit (because NYSE Arca ETFs trade with tighter spreads than Yahoo continuous futures).

Refuted if selected sector-months do not outperform unselected sector-months before costs, if mean excess return over `1/N` after costs and UK tax is at or below zero, if trading costs exceed a third of gross Sharpe ratio, or if the deflated Sharpe ratio fails the harness's 0.95 level.

## The result

The test: `scripts/backtest.py commodities-etf-momentum`, on Yahoo Finance daily bars for `GLD`, `SLV`, `DBB`, `DBA`, and `DBE` from 2004-11-19 to 2026-12-01 (5,542 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs (with Abdi–Ranaldo daily CHL spread estimates). The returns are before UK tax.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/commodities-etf-momentum.json`) has a DSR of 0.906, against 0.964 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

**Verdict label: candidate.** Look-ahead oracle, deflated Sharpe ratio (**DSR 0.959** against 0.95, over 1 trial), position (mean gross exposure 67.34%), UK tax, regulated venues, and **trading speed** all passed. Switching from Yahoo continuous futures (`commodity-momentum-long-broad`) to NYSE Arca commodity ETFs slashed trading costs from 61% of gross Sharpe (154.5% of capital) to **17%** of gross Sharpe (**29.3% of capital** over 22 years, well within Carver's one-third limit), with zero futures-roll warnings. However, **StepM failed** (does not reject zero alpha at a 10% family-wise error rate) and **excess after costs and tax failed** (−0.000242 a period against the buy-and-hold benchmark, identical to the −0.000242 excess over market competitor `GLD`).

| Metric | Strategy, net | Buy and hold (`GLD` from 2004) |
| --- | --- | --- |
| Total | +194.6% | +644.9% |
| A year | +5.0% | +9.5% |
| Volatility | 16.8% | 18.3% |
| Sharpe ratio | +0.38 | +0.59 |
| Max drawdown | −53.6% | −45.6% |

*(Because `GLD` began trading in November 2004 while `SLV`, `DBB`, `DBA`, and `DBE` launched in 2006–2007, the harness's static buy-and-hold benchmark allocated 100% to `GLD` on day 1 and held it throughout.)* Annualized net excess Sharpe over three-month Treasury bills was **+0.27** (`+0.0172` a period).

**The signal before costs (balanced 5-ETF window).** Evaluating the 225 monthly rebalances from 2007-01-05 to 2026-11-30 (after all five ETFs exist and the 252-day warm-up completes) gives a clean apples-to-apples comparison against equal-weight 1/5 across the same five ETFs:

| Slice (2007–2026 common window) | Observations | Mean gross (%/m) | t-stat | Hit rate | Annualized gross / compounded |
| --- | --- | --- | --- | --- | --- |
| Selected top-2 positive sector-months | 357 | +0.75% | +1.77 | 53.22% | — |
| Unselected sector-months | 768 | +0.32% | +1.32 | 52.60% | — |
| Selected − unselected spread (by month) | 197 | +0.32% | +0.71 | 54.82% | — |
| Gross inv-vol portfolio (0% on cash) | 225 | +0.46% | +1.32 | 47.56% | +5.54%/yr, vol 18.20%, SR +0.30 (+105.8%) |
| `1/N` equal-weight 5 commodity ETFs | 225 | +0.45% | +1.35 | 52.89% | +5.44%/yr, vol 17.39%, SR +0.31 (+107.8%) |
| `GLD` only | 225 | +0.75% | +2.22 | 55.56% | +9.02%/yr, vol 17.59%, SR +0.51 (+304.8%) |

Selection skewed toward precious metals (`GLD` 99, `SLV` 97, `DBE` 75, `DBB` 46, `DBA` 40 months).

**Did the thesis hold? Only partially — refuted on net benchmark excess and risk-adjusted improvement.** Replacing Yahoo continuous futures with regulated commodity ETFs cleanly solved cost drag (17% of gross Sharpe) and produced a positive gross selection spread (+0.32%/m vs −0.56%/q in `commodity-momentum-long-broad`), delivering +5.0%/yr net (excess Sharpe over bills +0.27). Yet the +0.32%/m spread was too noisy (`t = +0.71`) to offset concentrating into two sectors: even before costs over the balanced 2007–2026 window, the portfolio matched passive 1/5 equal-weight (Sharpe +0.30 vs +0.31, +105.8% vs +107.8%), suffered a −53.6% max drawdown (worse than `GLD`'s −45.6%), and failed excess return and StepM against the benchmark.

## What it did without

- **Broader sector and single-commodity dispersion.** Five sector ETFs (two of them precious metals, `GLD` and `SLV`) offer a narrow cross-section compared with the 20–31 individual commodity futures studied by Miffre and Rallis (2007) and Bakshi, Gao and Rossi (2019).
- **Explicit carry (term-structure) ranking.** Bakshi, Gao and Rossi (2019) show carry and momentum are distinct factors; ETF prices reflect rolled NAVs without exposing front-versus-deferred futures curve slope.
- **Equal-start benchmark alignment.** Starting the sample in 2004 when only `GLD` traded caused the default buy-and-hold benchmark to be 100% `GLD` rather than 1/5 across all five ETFs.
- **The full paper.** Only the abstract and summary findings of Bakshi, Gao and Rossi (2019) were read before testing; #1161 asks for a full review.

## Literature issues opened

- #1161: Bakshi, Gao and Rossi (2019), *Understanding the sources of risk underlying the cross section of commodity returns* (*Management Science*). Miffre and Rallis (2007) (#1071) and Shen, Szakmary and Sharma (2007) (#1148) already have open literature issues.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.95% | +5.00% |
| Sharpe ratio, net | +0.256 | +0.259 |
| Maximum drawdown | -54.3% | -54.3% |
| Costs, of capital | 27.5% | 25.0% |
| Deflated Sharpe ratio | 0.880 | 0.882 |

The verdict does not change.
