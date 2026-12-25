# High-volume daily reversal on biotech stocks (XBI)

## In brief

- **Claim:** A one-day drop in `XBI` on above-average daily volume should reverse the next trading day, beating buy-and-hold `XBI` on Sharpe ratio after costs and tax.
- **Rule:** Hold `XBI` long when its one-day return is negative and volume exceeds its 252-bar mean, and hold bills otherwise.
- **Result:** Sharpe −1.50 against XBI's +0.50 from 2007 to 2026, with a −23.0% annual return and −99.5% drawdown against XBI's +12.4% and −63.9%; rejected.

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

## Test and result

The harness tested `registry/strategies/xbi-high-volume-reversal.yaml` from `2007-02-08` to `2026-12-22` (`5,000` trading days, `239` months) in `backtests/xbi-high-volume-reversal.json`. The verdict is **rejected**. The thesis did not hold.

| Metric | `xbi-high-volume-reversal` | `XBI` buy and hold |
| --- | --- | --- |
| Annual return | −23.0% | +12.4% |
| Total return | −99.4% | +917.2% |
| Volatility | 18.1% | 31.1% |
| Sharpe ratio (over bills) | −1.50 | +0.50 |
| Sortino ratio | −1.97 | +0.71 |
| Maximum drawdown | −99.5% | −63.9% |

The strategy stayed in `XBI` on `22.9%` of trading days (`1,147` in-market days across `744` round-trip trades, mean gross exposure `22.8%`). It failed every performance gate:

- **Deflated Sharpe ratio:** `0.000` over `1` trial (bar `0.95`).
- **Excess after costs and tax:** Monthly Sharpe ratio over bills trailed `XBI` by `−0.5896` (`p = 0.9999` over `239` months, mean daily excess `−0.255%`).
- **StepM:** Alpha did not reject zero at the 10% family-wise error rate.
- **Maximum drawdown:** `99.5%`, far above the `50%` cap.
- **Pool candidate:** Failed with an exposure-null percentile of `0.0` (`p = 1.000`), an in-market daily return of `−0.451%`, and an in-market PSR of `0.000` (bar `0.95`).

Two forces drove the collapse. First, daily switching generated `29.6%` daily turnover and cumulative trading costs of `133.8%` of initial capital. The `trading speed` warning flagged that costs took `367%` of the strategy's Sharpe ratio before costs, over eleven times Carver's one-third cap. Second, high-volume declines in `XBI` did not produce a net rebound. In-market excess return over `XBI` averaged `−0.293%` per day, and five-factor plus momentum alpha was `−30.2%` a year (SE `3.6%`, `Mkt-RF` beta `0.37`).

Because `XBI` began trading in 2006, all `5,000` bars fall after the `1988-12-30` sample end of Campbell, Grossman, and Wang (1993). The `after the source` check failed with a raw Sharpe ratio of `−1.41` against `XBI`'s `+0.55` and a mean excess return of `−0.163%` per day. The `look-ahead oracle`, `position`, `tax`, `survivorship`, `regulated venues`, and `crisis windows` checks passed.

## Limitations and proxies

- **Share volume instead of turnover:** Campbell, Grossman, and Wang (1993) detrended log turnover (volume divided by shares outstanding). `yahoo-finance` reports raw share volume without daily ETF shares outstanding.
- **No order-flow decomposition:** Daily OHLCV bars cannot separate mechanical ETF redemptions from informed selling on clinical-trial or regulatory news.
- **Close-to-close execution:** Entering and exiting at daily closes pays full round-trip spread and impact costs on `744` short trades averaging `1.54` days.

## Wanted datasets

Recorded under `wanted` in `registry/strategies/xbi-high-volume-reversal.yaml`:

- `etf-creation-redemption-flows` (ETF Global / Bloomberg, paid, medium impact): Daily ETF shares outstanding and creation/redemption flows for `XBI` to measure turnover and isolate non-informational redemption shocks.
- `nyse-taq-orderflow` (NYSE TAQ / WRDS, paid, low impact): Daily signed order imbalance and closing-auction volume for `XBI` and its biotech constituents.

## Literature issues

- `#4118`: Review Campbell, Grossman & Wang (1993): Trading Volume and Serial Correlation in Stock Returns.
- `#4119`: Review Llorente, Michaely, Saar & Wang (2002): Dynamic Volume-Return Relation of Individual Stocks.
