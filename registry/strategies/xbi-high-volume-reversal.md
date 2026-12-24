# High-volume daily reversal on biotech stocks (XBI)

## Claim

A one-day decline in `XBI` (SPDR S&P Biotech ETF) on above-average daily trading volume reverses over the next trading session. Holding `XBI` only after a high-volume decline, and three-month US Treasury bills otherwise, should beat buying and holding `XBI` on Sharpe ratio after costs and tax. It should also cut maximum drawdown.

## Mechanism

Campbell, Grossman, and Wang (1993) model a market with risk-averse market makers and liquidity traders. When non-informational selling hits the market, prices must fall to induce market makers to absorb the extra supply. That liquidity shock produces both a negative daily return and abnormally high trading volume. Because the price drop reflects inventory pressure rather than lower fundamental value, next-day expected return rises as inventory clears.

`XBI` is an equal-weighted basket of US biotechnology stocks with high daily volatility and heavy institutional, hedge-fund, and retail ETF flow. When impatient sellers or redemptions push `XBI` down on heavy volume, liquidity providers earn a temporary price concession. Impatient sellers pay that concession through wider effective spreads and short-term price impact.

Informed trading pushes in the opposite direction. Llorente, Michaely, Saar, and Wang (2002) show that when heavy volume carries private or fundamental news, returns continue rather than reverse. If heavy-volume drops in `XBI` mostly reflect clinical-trial failures, regulatory shocks, or macro rate repricing, daily reversal will fail. Daily switching also pays round-trip transaction costs on every entry and exit, which can erase a small gross rebound.

## Sources

- **Main source:** John Y. Campbell, Sanford J. Grossman, and Jiang Wang, "Trading Volume and Serial Correlation in Stock Returns," *The Quarterly Journal of Economics* 108(4), November 1993, pp. 905–939. Their main daily CRSP sample runs from July 3, 1962 through September 30, 1987. Their extended daily sample (Sample D) runs through December 30, 1988. Publication date: `1993-11-01`. Sample end: `1988-12-30`. `XBI` launched in 2006, so the entire backtest is out of sample after both dates.
- **Secondary source:** Guillermo Llorente, Roni Michaely, Gideon Saar, and Jiang Wang, "Dynamic Volume-Return Relation of Individual Stocks," *The Review of Financial Studies* 15(4), 2002, pp. 1005–1047. This paper formalizes the boundary between hedging-driven reversal and information-driven continuation.

## What the dependency graph says

`yahoo-finance/XBI` is not a member of `registry/graphs/all.json` (built `2026-12-15`) and has no incoming edges in `registry/graphs/suggested-edges.json` (built `2020-01-01`). `XBI` also has no ticker research report in `docs/tickers/` yet. This thesis uses no dependency-graph edges.

## Rule and parameters

- **Universe:** `XBI` (SPDR S&P Biotech ETF, daily bars from `yahoo-finance`).
- **Horizon:** `daily`.
- **Benchmark:** `XBI` bought and held.
- **Signal:** At each daily close, compute `XBI`'s one-day close-to-close return (`lookback = 1`). Also compute the ratio of today's traded share volume to its trailing 252-bar mean (`volume_window = 252`). That window matches the one-year backward moving average of Campbell, Grossman, and Wang (1993).
- **Position:** Hold `XBI` long at full weight (`weights: equal`, `side: long`) on the next trading day when `return(price, 1) < 0` and `ratio(volume, mean(volume, 252)) > 1`. Otherwise hold three-month US Treasury bills (`DTB3`).
- **Parameters:** `lookback: 1`, `volume_window: 252`, `zero: 0`, `one: 1`. This test runs one rule and one parameter set, with no tuning.

## Expected and refuting results

- **Expected:** The strategy beats `XBI` bought and held on Sharpe ratio over bills after costs and tax. It passes the deflated Sharpe ratio bar (`0.95`), cuts maximum drawdown relative to `XBI`, and beats random equal-exposure subsets of `XBI` days (`pool candidate` check).
- **Refuted:** The strategy fails to beat `XBI` on Sharpe ratio over bills after costs and tax, or it fails the exposure-matched null (`pool candidate`). It also fails if daily turnover costs or fundamental-news continuation turn excess return negative after costs.
