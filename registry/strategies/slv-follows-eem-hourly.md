# Silver follows emerging-market stocks, hour by hour

## Thesis

**Claim.** The return of emerging-market stocks (`EEM`) over the last session predicts the return of silver (`SLV`) over the next hour, with the same sign. A rule that holds `SLV` long after an `EEM` rise and short after an `EEM` fall earns more, after costs, than `SLV` bought and held.

**Mechanism.** Silver is half a precious metal and half an industrial input (solar panels, electronics). Emerging-market stocks are a fast, liquid read of world growth and of risk appetite, and of the demand from China and other emerging economies for industrial metals. If the silver market takes that news in more slowly than the stock market, then silver catches up with a lag. Lo and MacKinlay (1990, `docs/literature/contrarian-profits-overreaction.md`) show that such positive cross-autocorrelation, where one asset's return predicts another's, gives about half the profit of a short-horizon strategy in US stocks. The trader who loses is the one who holds or trades silver at a price that hasn't yet taken in the news in stocks.

**Sources.**

- **The dependency graph's build as of 2020-01-01 (`all-2020-01-01`).** Its edge `yahoo-finance/EEM -> yahoo-finance/SLV` is a Granger edge on daily returns, at a lag of 1 day and a positive sign, with q 2.7e-04 (`registry/graphs/suggested-edges.json`). The build saw only data up to 2020-01-01, and was published on that date. So the span from 2020-01-01 is out of sample. An edge is a hypothesis, not a result (`docs/soundness.md` O10): usable edges keep only part of their size after the build (`papers/graph-edges-out-of-time/`).
- Lo and MacKinlay (1990) for the mechanism only. It studies US stocks, not silver.

**What the dependency graph says.** The same build has `SLV` predicted at a lag of 1 day, with a positive sign, by three equity series: `EEM`, `QQQ` and `NQ=F`. So the edges agree with each other: a rise in stocks leads a rise in silver. This thesis rests on the `EEM` edge. No research report on `SLV` exists in `docs/tickers/` yet. All three are daily edges between funds that close at the same time (16:00 New York), so stale closing prices do not explain them.

**The rule.** The bars are Alpha Vantage's hourly bars (back to 2006), 7 bars to a regular session.

- Each hour, read `EEM`'s return over the last 7 bars, one session. The daily edge is at a lag of one day, so one session is the look-back. It is not tuned.
- Hold `SLV` long for the next bar when that return is above 0, and short when it is below 0.
- `EEM` is only read (`reads`), never held.
- The benchmark is `SLV` bought and held.
- No parameter is fitted. This is one trial.

**Expected result.** A Sharpe ratio above `SLV`'s buy-and-hold, with a smaller drawdown, since the rule is short in long falls of stocks. The edge is daily, and a rolling 7-bar return holds part of the current session, so some of the edge may be lost in this hourly form.

**What refutes it.** A Sharpe ratio not above `SLV`'s after costs over the full span. Or, after 2020-01-01 (the build's date), a mean excess return over `SLV` that is not above 0: then the edge did not hold out of sample.
