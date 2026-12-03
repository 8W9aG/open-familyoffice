# Hold crude oil only in backwardation

Draw `draw-1203000053`: an explore draw for a weekly strategy in the commodities market. This thesis was written before any test.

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
