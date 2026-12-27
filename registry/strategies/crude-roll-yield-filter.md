# Hold crude oil only in backwardation

Draw `draw-1203000053`: an explore draw for a weekly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** USO earns more after a quarter of backwardation in the crude curve than after contango.
- **Rule:** Each week, hold USO while its 63-day return exceeds that of CL, else bills.
- **Result:** Sharpe -0.30 against USO's -0.04 from 2000 to 2026, with a drawdown of 97% against 98%; rejected.

## The claim

USO, which holds front-month WTI futures, earns more in the weeks after the crude curve was in backwardation than in the weeks after it was in contango. A rule that holds USO only after a quarter of backwardation, and holds bills otherwise, beats buy-and-hold of USO after costs.

## The mechanism

The Theory of Storage. When inventories are low, holders of physical oil value having it now (a high convenience yield), so the futures curve slopes down, which is backwardation. Gorton, Hayashi and Rouwenhorst find that the futures risk premium varies with inventories. A long futures position then earns the roll yield and the risk premium that hedgers pay to producers' speculators. When inventories are high, the curve is in contango. A fund that rolls front months, such as USO, then buys each new contract dearer than the old one, and loses the gap. The losers are the hedgers who pay the premium in backwardation, and in contango the passive long holders who pay the roll.

This draw first asked for the inventory itself, from EIA's weekly crude stocks. FRED doesn't carry them (series `WCESTUS1` does not exist there), and the registry has no EIA dataset. So the unit reads the curve's slope, which the paper ties to inventories, in place of the inventories.

## The sources

- Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2007). *The Fundamentals of Commodity Futures Returns.* NBER Working Paper 13249, July 2007. Published in *Review of Finance* 17(1), 35–105, in 2013. Its abstract: "Commodity futures risk premiums vary across commodities and over time depending on the level of physical inventories, as predicted by the Theory of Storage", and "the convenience yield is a decreasing, non-linear relationship of inventories". The working paper's sample is "between 1969 and 2006". Its sample end is 2006 and its publication July 2007. The journal page summary gives 1971 to 2010 for the published version, but that couldn't be read verbatim, so the working paper's dates are used.

## The proxy for the curve's slope

Yahoo's `CL=F` is the unadjusted front month: at each roll it jumps to the next contract's price, up in contango and down in backwardation (#464). USO holds the futures and pays the roll, so it has no such jump. So over a window, USO's return less `CL=F`'s return is about minus the sum of the roll gaps, which is the roll yield. It is positive in backwardation and negative in contango. The rule reads it as the change of `USO / CL=F` over the window.

The two series roll on different days: USO over four days about two weeks before expiry, and Yahoo near expiry at an unstated day. Since 2020 USO also holds later months. So a short window can hold one roll of one series and none of the other. A window of 63 trading days (a quarter, three rolls) dilutes that timing error.

## The exact rule

- Tickers: USO, and CL (Yahoo's `CL=F`), which is read only for the ratio. CL's own ratio to itself is constant, so its score never passes the condition and it is never held.
- Score: `return(ratio(price, ticker(CL)), window)` with `window: 63` daily bars.
- When: the score is above `zero: 0`.
- Sizing: hold the one ticker that passes (`top: 1`), fully, else bills. Rebalance weekly.
- Benchmark: USO bought and held.
- Parameters are set here, before the test, and not tuned.

## The result expected, and what refutes it

Expected: the rule is out of USO for much of 2009–2010, 2015–2016 and 2020, the great contango spells when USO lost most. So it beats buy-and-hold of USO, with a positive mean return after costs and a smaller drawdown.

Refuted if its mean excess return over USO after costs is at or below zero, or its mean return after costs is at or below the bill rate. The harness's deflated Sharpe ratio decides the verdict label. A pass needs more than beating USO, which lost most of its value since 2006.

## The result

The test: `scripts/backtest.py crude-roll-yield-filter`, on Yahoo's daily prices from 2000-11-28 to 2026-12-02 (6,536 periods), with idle cash at the three-month bill rate and UK tax. `CL=F` starts in 2000 and USO in April 2006, so the rule holds bills until 2007, when USO has a quarter of history.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.170 against the level 0.95, over 1 trial.

| Metric | Strategy, net | USO bought and held |
| --- | --- | --- |
| Total | −84.3% | −69.7% |
| A year | −6.9% | −4.5% |
| Volatility | 23.3% | 33.2% |
| Sharpe ratio | −0.26 | −0.03 |
| Max drawdown | −98.4% | −98.2% |

It was in the market 34.6% of the time over the whole span. Costs came to 18.5% of capital. Its beta to USO is 0.49. The harness reports that its return before costs isn't positive.

**The thesis did not hold.** The proxy read the curve as expected. It was out of USO for all of 2009, 2010, 2011, 2016 and 2017, and for most of 2015, the long contango spells. In 2015 it lost 12.5% where USO lost 46.0%. It was in for most of 2021 to 2024, when the curve was in backwardation. But backwardation came before each of the great falls: the rule was in for most of 2008 (−51.5%), 2014 (−42.0%) and 2018 (−30.2%), and for the first months of 2020 (−84.8% against USO's −67.8%). The curve flipped to contango only after the price had fallen, so the 63-day window left the rule in through the fall. It also gained little of USO's rebounds out of contango: it was out for all of 2009 (USO +18.7%), and made +0.8% in 2019 (USO +32.6%). So avoiding the roll cost in contango did not pay for being in at the tops.

**After the source.** The source's sample ends in 2006, so every week that USO could be held is after it. From 2007 the rule's Sharpe ratio is −0.24 against USO's +0.05, and its mean excess over USO is below zero. The harness's "before" Sharpe ratio of 17.6 is an artefact: before 2007 the rule held only bills, whose returns hardly vary.

## What it did without

- **The inventories.** The first idea read EIA's weekly US crude stocks, as the paper's inventories. FRED doesn't carry them, and the registry has no EIA dataset. The curve's slope stands in, which the paper ties to inventories.
- **The curve.** The slope comes from USO's return less the unadjusted front month's, so it holds only the roll gaps that fell in the window. The two series roll on different days, and since 2020 USO also holds later months. A real term structure, from two contract months, would measure it directly.
- **A quoted spread.** No page states USO's spread, so the harness estimates it from daily ranges (#1175).

## Literature issues opened

- Issue #1486: Gorton, Hayashi and Rouwenhorst (2013), the fundamentals of commodity futures returns.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -8.11% | -7.96% |
| Sharpe ratio, net | -0.305 | -0.298 |
| Maximum drawdown | -97.1% | -97.1% |
| Costs, of capital | 32.3% | 32.0% |
| Deflated Sharpe ratio | 0.060 | 0.064 |

The verdict does not change.
