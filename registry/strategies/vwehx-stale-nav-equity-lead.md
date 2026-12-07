# A high-yield mutual fund's stale price after rising stocks

Draw `draw-1204065853`: an explore draw for a daily strategy in the bond market. This thesis was written before any test.

## In brief

- **Claim:** A high-yield mutual fund's net asset value lags the stock market by more than a day.
- **Rule:** Each day, hold VWEHX when SPY's 5-day return is above 0, else bills.
- **Result:** Sharpe +0.09 against VWEHX's +0.52 from 1993 to 2026, with a drawdown of 20% against 31%; rejected.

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

## The result

**Rejected.** Run on 1993-02-09 to 2026-12-03, 8,513 daily periods, from SPY's first bar. One trial.

| Metric | Strategy, net | VWEHX bought and held |
| --- | --- | --- |
| A year | +2.8% | +4.9% |
| Volatility | 3.0% | 4.6% |
| Sharpe ratio | +0.09 | +0.52 |
| Max drawdown | -19.9% | -31.4% |

- The deflated Sharpe ratio is 0.707, below the level of 0.95. StepM does not reject zero alpha. Its mean excess over VWEHX held is -0.000058 a period after costs and UK tax.
- It is in VWEHX 58% of the time, with a turnover of 20% a rebalance.
- Costs took 77% of its Sharpe ratio before costs, over Carver's limit of a third. By that ratio, its Sharpe ratio before costs is about +0.4, still below VWEHX's +0.52. So the rule loses before costs too, and costs are not the only cause.
- The drawdown is shallower than VWEHX's, as the thesis expected, but the rule gave up more return than it saved.
- **Before and after the source** (Zitzewitz 2003, split at 2003-12-31). Before it, 2,746 periods: Sharpe ratio +2.05 against VWEHX's +1.45, with a mean excess of -0.002% a period. After it, 5,767 periods: Sharpe ratio +0.53 against VWEHX's +0.94, with a mean excess of -0.011% a period. So the rule earned more per unit of risk than the fund only up to 2003, and less after. That fits the stale-price lag shrinking when funds adopted fair-value pricing after the 2003 trading scandals. But the split is one date, and the test does not show the cause.

The thesis is refuted: the net Sharpe ratio is below VWEHX's and the deflated Sharpe ratio is below the level. The lag that lasts beyond a day did not pay over the whole span, and it did not pay after 2003.

## What it had to do without

- **A same-day trade.** The sources' traders bought before the 4 p.m. cut-off on the day stocks rose. The harness fills one bar after the newest data, so this test reads only the lag that lasts more than a day. Most of the stale-price gain is on the first day, so the test can't reject the same-day trade.
- **A fund's cost model.** The harness charges VWEHX as a US stock: a fee a share and a spread estimated from daily ranges. A no-load fund has no spread, but a broker charges a fee a trade, and Vanguard's frequent-trading policy bars a purchase within 30 days of a redemption. So the costs are not a fund's real costs, and the rule can't be traded as tested.
- **The span before SPY.** VWEHX's prices start in 1980, but SPY's start in 1993, so the run starts in 1993. The years before 2003, when the lag was largest, are only 11 of the 34.

## Literature issues opened

- Issue #1922: Zitzewitz (2003) and Chalmers, Edelen and Kadlec (2001), on stale prices in mutual fund NAVs.
