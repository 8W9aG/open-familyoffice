# A high-yield mutual fund's stale price after rising stocks

Draw `draw-1204065853`: an explore draw for a daily strategy in the bond market. This thesis was written before any test.

## The claim

The net asset value (NAV) of a high-yield bond mutual fund lags the stock market by days. So each day, hold VWEHX, the Vanguard High-Yield Corporate Fund, when SPY's return over the last 5 daily bars is above 0, and three-month bills otherwise. The rule earns more per unit of risk than VWEHX bought and held.

## The mechanism

A mutual fund sells and redeems its shares at one price a day, its NAV, which is struck from the last prices of the bonds it holds. High-yield bonds trade over the counter and seldom. So many of the prices in the NAV are stale: they are an evaluator's matrix prices or trades from days before. When stocks rise, the bonds' true values rise too, but the NAV shows it only over the next days, as the bonds trade and the evaluators mark them up. An investor who buys at the stale NAV after stocks rose, and redeems after the NAV caught up, takes the gain from the fund's other holders. The fund's long-term holders lose: the trader's purchase dilutes them.

This differs from `hyg-equity-lead` and `hyg-equity-lead-hourly`, which were rejected. They held HYG, an exchange-traded fund, whose own price follows SPY within the day, and the weekly one lost its edge to the estimate of HYG's spread. A mutual fund has no exchange price: the lag is in the NAV itself, and a no-load fund has no bid/ask spread.

## The sources

- Zitzewitz (2003), "Who Cares about Shareholders? Arbitrage-Proofing Mutual Funds", Journal of Law, Economics, and Organization 19(2), 245–280. Its journal abstract states that, by trading on stale-price predictability, investors can earn 10–25% a year in asset classes such as small-cap equity and high-yield and convertible bonds. Its full text could not be read (SSRN refused the fetch, and the Stanford working paper's link was not read), so its rule, its lag and its sample end were not read. The split for the out-of-sample check is at its publication year, 2003.
- Chalmers, Edelen and Kadlec (2001), "On the perils of financial intermediaries setting security prices: the mutual fund wild card option", Journal of Finance 56(6). It reports the same stale-NAV predictability. Its page could not be read (SSRN refused the fetch).
- `hyg-equity-lead`: the same signal on HYG, weekly. Rejected, with costs that took 171% of its Sharpe ratio before costs.

## The exact rule

- Ticker traded: VWEHX.
- Signal ticker: SPY, read with `ticker()`. It is listed in `tickers` only so that the rule can read it: a `when` that is true only on VWEHX keeps it out of the book (#1411).
- Horizon: daily.
- Signal: hold while `return(ticker(SPY), lookback) > 0`, with `lookback: 5` daily bars, one week, as in `hyg-equity-lead`, so that the two differ only in the fund and the horizon. It is the only parameter, and it was not searched.
- Sizing: the whole book long VWEHX while the signal holds, else bills.
- Benchmark: VWEHX bought and held, set with `benchmark: VWEHX`.
- Timing: the harness fills one bar after the newest data it reads, so the trade is placed a day after the last SPY close in the signal. The sources' traders acted the same day, before the 4 p.m. cut-off. So the test reads only the part of the lag that lasts beyond a day.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above VWEHX's, with a smaller drawdown, because the NAV's lag lasts more than a day for bonds that trade seldom.

Refuted if the net Sharpe ratio is at or below VWEHX's, or the deflated Sharpe ratio is below the harness's level.

Even if it holds, it can't be traded as tested. Vanguard's frequent-trading policy bars a purchase into a fund within 30 days of a redemption from it, and other brokers charge a fee for a short-term redemption. Funds also adopted fair-value pricing after the 2003 scandals, which Zitzewitz's paper helped expose, so the lag may be smaller after 2003.
