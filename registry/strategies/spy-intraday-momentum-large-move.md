# SPY intraday momentum on large morning moves

## What failed in `spy-intraday-momentum-confirm-timed`

It read its first-bar signal from the right bar, and its return before costs was positive. But it earned +0.7% a year against bills' +4.4% a year from 2024 to 2026. Costs came to 4.6% of capital, 70% of its Sharpe ratio before costs. It traded on every day whose two signals agreed in sign, however small the morning move was. A small move pays the full spread for a small expected gain.

## The claim

When the morning move is large against SPY's recent hourly volatility, and the 13:30 to 14:30 hour agrees with it, SPY's last half-hour follows it by enough to pay the spread. Trading only those days earns more than bills after costs.

## The mechanism

As in `spy-intraday-momentum`: Gao, Han, Li and Zhou find that the return from the previous close to the first half-hour predicts the last half-hour. Hedgers of leveraged ETFs and options rebalance late in the day in the direction of the day's move, and informed traders who trade late add to it. The traders who supply that late liquidity lose to the rule. A large morning move makes the hedgers' late rebalancing larger, so the late move is larger too. The paper finds the predictability stronger on volatile days and weak on calm days. A rule that trades fewer, larger days pays the spread less often, on the days with the larger expected move.

## The sources

- Gao, Han, Li and Zhou (2018), "Market intraday momentum", *Journal of Financial Economics*, reviewed in `docs/literature/market-intraday-momentum.md`. Its sample runs from 1993 to 2013 (sample end 2013), and it was published in 2018. It splits its sample by volatility and finds the effect stronger on volatile days.
- `spy-intraday-momentum-confirm-timed`'s run: costs took 70% of a positive Sharpe ratio before costs.

## The exact rule

`spy-intraday-momentum-confirm-timed`'s rule with one change: the first-bar signal must exceed SPY's hourly volatility, not zero.

- At the 14:30 New York decision, `r1` is `return(lag(price, 4), 1)`, the return from the previous close to 10:30. `r2` is `return(price, 1)`, the hour from 13:30 to 14:30.
- `sigma` is `volatility(price, 140)`, the standard deviation of SPY's last 140 one-hour returns, about 20 trading days of 7 bars.
- Hold SPY long from 15:30 to 16:00 when `r1 > sigma` and `r2 > 0`. Hold it short when `r1 < -sigma` and `r2 < 0`. Hold bills otherwise.
- `family: spy-intraday-momentum`. The benchmark is cash.

`r1` includes the overnight return, so it is larger than a typical hour. A threshold of one hourly standard deviation keeps the days with a large morning move, by my estimate under half of all days. The threshold and the window are set here before the test and are not tuned.

## The result expected, and what refutes it

Expected: a mean excess return over bills after costs above zero, and costs that take a smaller share of the Sharpe ratio before costs than the 70% of `spy-intraday-momentum-confirm-timed`.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio, over its family's trials, is below the harness's level. Yahoo keeps about two years of hourly bars, so the test has little power.
