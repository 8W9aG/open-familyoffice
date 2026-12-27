## In brief

- **Claim:** Commodity funds whose 12-1 month gain came in many small daily steps keep rising.
- **Rule:** Each day, hold the two of GLD, SLV, DBA, DBB and DBE with a positive 12-1 month return and the highest share of up days less down days.
- **Result:** Sharpe +0.18 against buy and hold's +0.28 from 2005 to 2026, with a drawdown of 59% against 56%; rejected.

## Thesis

**The claim.** Among five US-listed commodity funds (GLD, SLV, DBA, DBB, DBE), the funds that rose over the last 12 months skipping the newest month, and rose in many small steps, keep rising. A long-only book that holds the two smoothest such winners, checked each day, beats 1/N of the five funds.

**The mechanism.** Da, Gurun and Warachka (2014) propose the "frog in the pan" hypothesis: investors notice a few large moves more than many small ones. When a gain arrives as many small daily gains, the price under-reacts to it, and the under-reaction corrects slowly over the next months. When the same gain arrives in a few jumps, investors notice it, and the price does not continue. The losers are the investors who sell a winner too early because they did not notice its slow, steady rise. Commodity funds can have the same effect. A slow change in supply or demand, such as a drought that grows over a season or a steady rise in industrial demand, moves futures prices in small daily steps. A shock, such as an OPEC decision, moves them in one jump.

**The sources.** Da, Z., Gurun, U. G. and Warachka, M. (2014), "Frog in the Pan: Continuous Information and Momentum", *Review of Financial Studies* 27(7), 2171–2218, doi:10.1093/rfs/hhu003. Read from the authors' PDF on 2026-12-10. Its US stock sample "ends in 2007". Its RFS Advance Access was "published February 5, 2014". So the backtest splits at 2007-12-31. The paper defines information discreteness as ID = sgn(PRET) × [%neg − %pos], where PRET is the return "over the past twelve months after skipping the most recent month", and %pos and %neg are the shares of days in that formation period with positive and negative returns. Its momentum decreases "from 5.94% for stocks with continuous information during their formation period to –2.07% for stocks with discrete information". Gray and Vogel (2016), `docs/literature/quantitative-momentum.md`, use the same measure to keep the smoother half of momentum winners. The paper tests stocks. The move to commodity funds is this unit's own assumption, not the paper's finding. Crossref lists no retraction or correction for the DOI.

**Related units.** On the same five funds, `commodities-etf-momentum` holds the top two of the 252-day return, monthly, and was rejected. `time-series-momentum-long-commodities` holds each fund with a positive 252-day return, monthly, and was rejected. `commodity-etf-trend-filter` was also rejected. This unit keeps the winners' gate and changes only which winners it holds: the smoothest, not the largest gain.

**What the dependency graph says.** No report in `docs/tickers/` covers these five funds, and the graph's edges are on the Modal Volume, not in this checkout. The rule uses no edge.

**The exact rule.** At each day's decision, for each fund:

- PRET is the return of its close from `formation` + `skip` = 252 weekday bars ago to `skip` = 21 weekday bars ago.
- Smoothness is %pos − %neg: the share of the 231 one-bar returns in that window above `zero`, less the share below `zero`. For a winner, this is −ID.
- Only a fund with PRET above `zero` can be held.
- Hold the `holdings` = 2 winners with the highest smoothness, in equal shares, each capped at `half` = 0.5. When only one fund is a winner, half the book is in bills. When none is, all of it is.

The benchmark is 1/N of the five funds held long.

**The result expected.** A Sharpe ratio above the benchmark's over the full sample, and a positive mean excess over the benchmark after 2007-12-31. It should also beat `commodities-etf-momentum`, which holds the largest gains in place of the smoothest.

**What refutes it.** A mean excess over the benchmark at or below 0 after costs, over the full sample or after 2007-12-31.

## The test

`uv run python scripts/backtest.py commodity-etf-frog-in-the-pan`, one trial, on Yahoo's daily bars from 2005-11-21 to 2026-12-09 (5,295 periods), with a decision each day. The grammar already had each operator that the rule needs (`lag`, `mean`, `gt`, `lt`, `return`, `difference`), so no code changed.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.840 against the level 0.95, over 1 trial. StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.000220 a period.

| Metric | The strategy, net | Buy and hold | 1/N of the five |
| --- | --- | --- | --- |
| A year | +4.2% | +9.9% | +5.1% |
| Volatility | 20.2% | 18.6% | — |
| Sharpe ratio | +0.22 | +0.50 | +0.27 |
| Max drawdown | −58.5% | −45.6% | −58.9% |
| Mean gross exposure | 76.7% | 100% | 100% |

Buy and hold holds GLD only until SLV, DBA, DBB and DBE list (the `benchmark tickers` warning), and gold's rise after 2007 gives it most of its return. The verdict reads buy and hold. The book was in the market on 87% of days.

**After the source.** Before the paper's sample end (530 periods to 2007-12-31), the book's Sharpe ratio was +1.27 against the benchmark's +1.31. After it (4,765 periods), it was +0.23 against +0.51, with a mean excess of −0.018% a period. So the edge does not hold after the source's date, and it did not hold before it either.

**Against the related units.** `commodities-etf-momentum`, which holds the two largest 252-day gains each month, earned a Sharpe ratio of +0.29. `time-series-momentum-long-commodities` earned +0.26. Ranking the winners by smoothness in place of size did not improve on either. Part of the gap is cost: the daily decision turns the book over more, and the trading-speed warning says costs take 39% of the Sharpe ratio before costs. The alphas on the Fama–French five factors with momentum (+2.6% a year, standard error 4.3%) and on Carhart's four (+1.9%, 4.3%) are not distinguishable from 0. The book loads on stock momentum (0.23) and the market (0.25).

**Whether the thesis held.** No. The smoothest commodity-fund winners did not beat holding the funds, before or after 2007. With only five funds, the rule mostly chooses which two of three or four winners to hold, so smoothness has little room to sort. A test with the paper's design needs a wide cross-section of futures, which the `wanted` entry names.

**What it had to do without.** Five funds in place of a cross-section of individual futures, and a sample that starts when the funds listed, from 2004 to 2007. Yahoo's closes, with no fund-level quoted spreads for DBA, DBB and DBE, so they pay the range estimate. Daily decisions, where the paper forms portfolios each month and holds them for six months.

**Literature.** Da, Gurun and Warachka (2014) has no page in `docs/literature/`. Gray and Vogel (2016), which uses its measure, has one. Issue #2567 asks for a review of the paper.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.21% | +3.35% |
| Sharpe ratio, net | +0.168 | +0.175 |
| Maximum drawdown | -59.2% | -59.1% |
| Costs, of capital | 122.9% | 116.7% |
| Deflated Sharpe ratio | 0.780 | 0.789 |

The verdict does not change.
