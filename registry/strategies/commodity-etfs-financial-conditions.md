# Commodity ETFs while financial conditions loosen

Draw `draw-1210011601`: explore, commodities, weekly. The draw suggested DBA, DBE, DBB, USO and SLV, and Yahoo Finance.

## In brief

- **Claim:** commodity ETFs earn more per unit of risk when held only while the Chicago Fed's financial conditions index is falling.
- **Rule:** each week, hold DBA, DBB, DBE, GLD and SLV in equal fifths when the NFCI fell over its last 4 weekly values, else bills.
- **Result:** Sharpe +0.33 against buy and hold's +0.31 from 2004 to 2026, with a drawdown of 46% against 56%, and a DSR of 0.939 with price impact (#3492); rejected.

## Thesis

Written on 2026-12-10, before any test.

**Claim.** A basket of commodity ETFs earns more per unit of risk when it is held only in the weeks after the Chicago Fed's National Financial Conditions Index (NFCI) fell over the last four weeks, and is in bills in the other weeks.

**Mechanism.** Commodity futures are held by leveraged and financial investors as well as by hedgers. When financial conditions tighten, credit spreads widen, funding costs rise, the dollar usually gains, and leveraged holders cut risk. Commodity prices then fall on those sales and on lower expected demand. When conditions loosen, the reverse happens. The NFCI sums 105 measures of risk, credit and leverage in money, debt and equity markets, so it sees a tightening that is not yet in commodity prices. The ones who lose to the rule are the holders who sell in a tightening after the price has fallen, and the index funds that hold the full basket through every tightening.

**Sources.**

- No paper in `docs/literature/` tests the NFCI against commodities. This is an explore draw built from registered data and the literature already reviewed here, with no web search (an unattended run, #1528). So the spec sets no `source`, and there is no sample end or publication date to split at.
- `docs/literature/commodity-futures-facts.md` (Gorton and Rouwenhorst 2006) finds that commodity futures returns are procyclical. Its follow-up finds that the monthly correlation of commodities with stocks rose to 0.52 from 2005 to 2014. This is the base of the claim that commodities move with financial risk.
- `docs/literature/value-momentum-everywhere.md` (Asness, Moskowitz and Pedersen 2013) finds that funding-liquidity shocks move the returns of commodity strategies. It is about the cross-section, not about the level of the basket, so it supports the mechanism only in part.

**What the dependency graph says.** No ticker report (`docs/tickers/<TICKER>.md`) exists for DBA, DBB, DBE, GLD or SLV, and the NFCI is not a registered ticker, so the graph (build of 2026-12-08) has no edge from it. The thesis uses no edge of the graph, and the spec names none.

**The exact rule.**

- Tickers: DBA (agriculture), DBB (base metals), DBE (energy), GLD (gold) and SLV (silver). They are one fund for each sector, so energy is not counted twice, as it would be with both DBE and USO.
- Signal: FRED's `NFCI`, weekly, as known at each decision from its vintages. Its change over the last `weeks` = 4 weekly values: the newest value less the value 4 weeks before it. A negative NFCI change is a loosening.
- When the change is below `zero` = 0, hold the five ETFs in equal weights. Otherwise hold bills.
- Rebalance weekly. The benchmark is the default: buy-and-hold of the five ETFs in equal weights.

**The result expected.** A higher Sharpe ratio than the buy-and-hold basket over 2007 to 2026, with a lower maximum drawdown, because the rule should be in bills for most of the second half of 2008, early 2020 and 2022.

**What would refute it.** A Sharpe ratio at or below the buy-and-hold basket's, or a verdict of `rejected`. A rule that avoids the large drawdowns but misses the rebounds that start while conditions are still tight would also show the mechanism is too slow to use.

## Result

Tested on 2026-12-10 with `scripts/backtest.py commodity-etfs-financial-conditions`, one trial. The record is `backtests/commodity-etfs-financial-conditions.json`.

| | Strategy, net | Buy and hold | 1/N |
| --- | --- | --- | --- |
| Return a year | +5.7% | +9.8% | +5.3% |
| Volatility | 12.8% | 18.3% | |
| Sharpe ratio | +0.35 | +0.50 | +0.28 |
| Maximum drawdown | −44.9% | −45.6% | −58.8% |

The run covers 2004-11-23 to 2026-12-09. The rule was in the market 60% of the time, at a mean gross exposure of 60%. Costs took 28% of its Sharpe ratio before costs.

**Verdict: rejected.** The DSR is 0.949, just under the level of 0.95, over 1 trial. StepM does not reject a zero alpha. The mean excess over buy and hold after costs and tax is below 0. The in-market test fails: in the weeks it holds the basket, its return is no better than an exposure-matched random hold (null p = 0.71).

**Did the thesis hold?** No. The rule's Sharpe ratio is below buy and hold's, and the drawdown is almost the same, 45% against 46%. So the gate did not keep the basket out of its large falls. It beats 1/N (+0.35 against +0.28, and a drawdown of 45% against 59%), but that is mostly from the time in bills: in the market its Sharpe ratio a period is 0.034 against the basket's 0.047. A fall in the NFCI over 4 weeks does not pick the better weeks for commodities. The refutation in the thesis applies.

**The benchmark.** The harness's buy and hold holds GLD only from 2004-11-22, because DBA, DBB, DBE and SLV list later, and it lets each weight drift. Gold rose most over the period, so buy and hold is mostly gold. The thesis named "buy-and-hold of the five ETFs in equal weights", and that is closer to the 1/N row, which the rule beats. The verdict reads buy and hold, as the harness decides (#1903), and this write-up keeps that verdict.

## What it had to do without

- **ETFs from 2007, not futures from 1971.** The NFCI starts in 1971, but DBA, DBB and DBE list in 2007. So the test sees only two long tightenings, 2008 and 2022, and Covid's short one. Gold dominates the first years.
- **No source.** No reviewed paper tests the NFCI against commodities, so the 4-week change and the zero line are this test's own choices. There is no out-of-sample split.
- **The NFCI's vintages.** The harness reads the NFCI as it was known at each week from FRED's vintages, with an estimated first release before its first vintage. Its first vintage in the pull is 2017-09-08, so for 2004 to 2017 the rule reads the values as revised in 2017. The NFCI is revised every week, as its weights are estimated again, so those values are not the ones known then. The hourly tick reads the series from the Volume, where this run uploaded `observations/fred/NFCI.jsonl` at 2026-12-10T01:22Z.

## Wanted

The spec records continuous commodity futures from Norgate Data under `wanted`, so that the rule sees the tightenings from 1971 to 2007.

## Literature issues

None opened. The thesis cites only pages already in `docs/literature/`, and this unattended run read no new source.

## Note, 2026-12-12: protocol version 9

From 2026-12-12 (#2745), the PSR and the DSR allow for the lag-1 autocorrelation of the excess over bills (the 2026 form of López de Prado, Lipton and Zoonekynd). This strategy's $\hat\rho_1$ is −0.035. A negative $\hat\rho_1$ makes the Sharpe ratio more certain. The rerun's DSR is 0.956, against 0.949 before, and the level is 0.95. The old formula on the same returns stays below 0.95, so the formula moves the verdict. The other gating checks don't all pass, so the verdict is candidate, not paper trade.

**Note, 2026-12-23 (#3492): the verdict is now "rejected", not "candidate".** Protocol version 15 charges square-root price impact on each price fill, with `Y = 0.5`. The Sharpe ratio over the bills goes from +0.36 to +0.33, and the deflated Sharpe ratio goes from 0.956 to 0.939, under the level of 0.95. The text above gives the record before price impact.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.22% | +5.37% |
| Sharpe ratio, net | +0.329 | +0.341 |
| Maximum drawdown | -46.4% | -46.4% |
| Costs, of capital | 118.3% | 110.9% |
| Deflated Sharpe ratio | 0.939 | 0.945 |

The verdict does not change.
