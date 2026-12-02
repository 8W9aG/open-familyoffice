# Gold timing on broad US dollar trend

Draw `draw-1202001858`: an explore draw for a weekly strategy in the commodities market. This thesis is committed before any test.

## The claim

At the start of each week, hold `GLD` when FRED's Nominal Broad US Dollar Index (`DTWEXBGS`, real-time ALFRED vintages) is below its trailing 126-bar (six-month) moving average. Hold three-month Treasury bills (`DTB3`) otherwise. Holding gold only while the trade-weighted dollar trends downward avoids strong-dollar headwinds while keeping turnover low, earning a higher net Sharpe ratio and shallower maximum drawdown than buying and holding `GLD`.

## The mechanism

Capie, Mills and Wood (2005) find that gold historically hedged US dollar depreciation, and Reboredo (2013) documents significant average and tail dependence between gold gains and US dollar declines across major currencies. Because gold is priced globally in US dollars and pays no coupon, a weakening dollar reduces its local-currency cost for non-US buyers and reflects easier US monetary conditions, boosting demand for bullion. A strengthening dollar creates the opposite headwind, as during the 2013–2015 gold bear market.

FRED publishes `DTWEXBGS` weekly (each Monday with the prior week's daily observations), so a weekly rebalance matches its publication cadence cleanly, while a six-month moving average filters out week-to-week FX noise. Those who lose to the rule are passive gold holders who sit through sustained strong-dollar drawdowns.

## The sources

- Capie, F., Mills, T. C. and Wood, G. (2005). Gold as a hedge against the dollar. *Journal of International Financial Markets, Institutions and Money* 15(4), 343–352. <https://doi.org/10.1016/j.intfin.2004.07.002>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- Reboredo, J. C. (2013). Is gold a safe haven or a hedge for the US dollar? Implications for risk management. *Journal of Banking & Finance* 37(8), 2665–2676. <https://doi.org/10.1016/j.jbankfin.2013.03.020>. Only its citation and summary findings were read here. A literature issue will be opened for a full review.
- The 126-bar (six-month) moving average window is an un-tuned choice fixed before testing to track medium-term dollar regimes without the high turnover of short windows.

## The exact rule

- Ticker: `GLD` (SPDR Gold Shares), from Yahoo Finance.
- Series: `fred` / `DTWEXBGS` (Nominal Broad US Dollar Index, daily bars starting January 2006, real-time ALFRED vintages).
- Horizon: `weekly`. The rule acts once each week.
- Parameters: `window: 126`.
- Signal (`score`): `price`.
- Condition (`when`): `series(fred.DTWEXBGS) < mean(series(fred.DTWEXBGS), window)`.
- Sizing: `weights: equal`, `side: long` (100% `GLD` when the dollar index is below its trailing 126-bar mean; 100% three-month Treasury bills otherwise).
- Benchmark: the default, `GLD` bought and held.

## The result expected, and what refutes it

Expected: low turnover and trading costs (well under Carver's one-third limit of gross Sharpe), mean gross exposure near 45% to 55%, a shallower maximum drawdown than `GLD`, and a higher net Sharpe ratio than `GLD` buy-and-hold.

Refuted if mean excess return over `GLD` after costs and UK tax is at or below zero, if net Sharpe fails to beat `GLD`, if DSR fails 0.95, or if `GLD` performs as well or better during strong-dollar regimes than during weak-dollar regimes (for instance, during the 2022–2026 rally when gold climbed alongside a firm US dollar).
