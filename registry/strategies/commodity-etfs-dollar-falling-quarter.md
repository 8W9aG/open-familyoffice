# Commodity ETFs after the broad dollar falls, held a quarter

Draw `draw-1209110050`: an explore draw for a quarterly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** A fall in the broad US dollar over a quarter is followed by a rise in commodity prices.
- **Rule:** Each quarter, hold DBA, DBB, DBE, USO and SLV in equal shares if FRED's broad dollar index fell over the last quarter, else bills.
- **Result:** Sharpe +0.10 against buy and hold's +0.12 from 2006 to 2026, with a drawdown of 62% against 74%; rejected.

## The claim

A fall in the US dollar is followed by a rise in commodity prices. So, at the start of each quarter, hold five commodity ETFs if the Fed's broad dollar index fell over the last quarter, and hold bills if it rose. This earns more of the commodities' return per unit of risk than holding the five all the time.

## The mechanism

Most commodities are priced in dollars. When the dollar falls, a commodity costs less in other currencies. So demand from outside the US goes up, and producers outside the US get less for each barrel or bushel, so they supply less. Both push the dollar price up. Stocks and contracts are slow to adjust, so the move in the dollar price can take more than one quarter to complete. Those who lose to the rule are commodity holders who are slow to price the dollar's fall, and the producers who hedge or sell forward at a price that is out of date.

## The sources

- Akram, Q. F. (2008). Commodity prices, interest rates and the dollar. Norges Bank Working Paper 12/2008, published 21 August 2008. Later in *Energy Economics*, 31(6), 2009. Only the working paper's abstract was read. It says that the analysis "is based on structural VAR models estimated on quarterly data over the period 1990q1–2007q4", and that "a decline in the dollar leads to a surge in commodity prices." Sample end: 2007q4 (2007-12-31). Published: 2008-08-21.
- The abstract does not state a lag for the dollar's effect, or say that a quarter's fall forecasts the next quarter. The one-quarter lead, the broad index and the five ETFs are this test's choices, not the paper's.
- The related unit `commodity-currencies-lead-commodities` reads commodity exporters' currencies each day, after Chen, Rogoff and Rossi (2010). It was rejected. This unit reads a different series (the broad dollar, not three commodity currencies), on a different clock (each quarter, not each day), after a different source. So it is a new idea, not a revision of that unit.

## The exact rule

- Tickers: DBA (agriculture), DBB (base metals), DBE (energy), USO (crude oil) and SLV (silver).
- Signal: FRED's nominal broad US dollar index, `DTWEXBGS` (daily, from 2006), as known at each bar.
- Horizon: quarterly. The rule acts at the start of each quarter and holds for the quarter.
- Hold each ticker while `return(series(fred.DTWEXBGS), lookback) < 0`, with `lookback: 63` of the series' daily values, about one quarter.
- Sizing: equal weights, long only, capped at a fifth. The signal is the same for all five, so the book holds all five or only bills.
- No parameter is tuned. The 63-value window is one quarter, to match the paper's quarterly data.

## The result expected, and what would refute it

- Expected: a Sharpe ratio above that of the five held long all the time (the benchmark), with a smaller drawdown, from 2007 to 2026. It should also hold after the source's date, 2008-08-21, because almost the whole sample is after it.
- Refuted: a Sharpe ratio at or below the benchmark's, or an edge that is only in the 2008 crash, when the dollar rose and commodities fell together.

## The test

`uv run python scripts/backtest.py commodity-etfs-dollar-falling-quarter`, from 2006-07-05 to 2026-12-08 (5,140 daily periods). It was the first and only trial of this rule.

| | The rule | Buy and hold |
|---|---|---|
| Return a year | +3.1% | +3.2% |
| Volatility | 13.4% | 30.6% |
| Sharpe | +0.17 | +0.20 |
| Maximum drawdown | −68.4% | −78.0% |

The verdict is **rejected**. The rule held the five ETFs in 50% of the periods, and bills in the rest. It earned about the same return a year as buy and hold, with less than half its volatility. But its Sharpe ratio is lower, and in the periods when it held the ETFs, its mean return was 0.004 percentage points a day below the benchmark's. The checks that failed:

- **Deflated Sharpe ratio:** 0.78 against the level of 0.95.
- **StepM:** it does not reject a zero alpha.
- **Excess after costs and tax:** its mean excess over the benchmark is −0.018% a period.
- **Exposure null:** a random book with the same time in the market does as well 66% of the time (p = 0.66).

**After the source.** The split is at the source's sample end, 2007-12-31. Before it (376 periods), the rule's Sharpe was +0.99 against +0.59. After it (4,764 periods), the Sharpe was +0.24 against +0.24, so the rule added nothing to buy and hold after the paper's data. The 18 months before the split are too few to show an edge, and most of the benchmark then was USO and SLV only.

**Did the thesis hold?** No. A quarter's fall in the broad dollar did not forecast the next quarter's commodity return. The rule's smaller drawdown comes from the time that it spent in bills, not from good timing: its Sharpe ratio is no better than that of buy and hold. The paper's finding, that a decline in the dollar "leads to a surge in commodity prices", may be a move at the same time as the dollar's fall, which a rule that acts one quarter later cannot catch. This agrees with the related daily unit `commodity-currencies-lead-commodities`, which was also rejected.

## What it had to do without

- **The paper's body.** Only the abstract was read, so the paper's lag for a dollar shock is not known. Issue #2373 asks for it.
- **A long sample.** The DB funds start in 2007, and DTWEXBGS starts in 2006. So the test has about 80 quarterly signals, and only 18 months are before the source's sample end. The benchmark holds only USO and SLV until the DB funds start.
- **Futures.** The ETFs roll front-month futures, so their returns include the roll cost of contango, which a commodity price index does not.

## Literature issues opened

- Issue #2373: Akram (2008), commodity prices, interest rates and the dollar.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.11% | +2.20% |
| Sharpe ratio, net | +0.098 | +0.104 |
| Maximum drawdown | -61.6% | -61.6% |
| Costs, of capital | 16.3% | 13.6% |
| Deflated Sharpe ratio | 0.671 | 0.681 |

The verdict does not change.
