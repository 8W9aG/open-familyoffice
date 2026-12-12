# Two high-yield rules and four other sleeves, rebalanced weekly, with inverse volatility

Draw `draw-1212051037`: an explore draw for a weekly portfolio in the bonds market. The draw named the six strategies and the weighting, and they are taken as drawn. This thesis is committed before any test.

## The claim

The six drawn rules, held as sleeves of one bankroll with inverse-volatility weights over the last 252 daily periods and set again each week, give a Sharpe ratio over cash above that of the best member alone on the same calendar.

## The members

Each member is run alone, with its own parameters, as it is registered. Its recorded result alone, from `backtests/<id>.json` (the daily Sharpe ratio over cash, times the square root of 252):

| Member | Market | Horizon | Sharpe over cash | Verdict |
| --- | --- | --- | --- | --- |
| `volatility-managed-spy` | equities | monthly | +0.53 | candidate |
| `hyg-uk-rate-easing` | bonds | quarterly | +0.32 | rejected |
| `eurusd-carry-calm-fx` | FX | monthly | +0.17 | rejected |
| `hyg-financial-conditions-easing` | bonds | weekly | −0.02 | rejected |
| `eurusd-carry-real-value` | FX | monthly | −0.22 | rejected |
| `football-cod-overreaction-deciles` | sports betting | monthly | −0.53 | rejected |

The two bond members hold HYG or bills: `hyg-uk-rate-easing` by the UK three-month rate over six months, and `hyg-financial-conditions-easing` by the Chicago Fed's NFCI over four weeks. The football member bets on teams whose recent points fall short of what their prices implied, and its recorded bankroll lost 100% at its worst.

The portfolio holds a betting strategy and price strategies, so the harness runs it as a mixed portfolio of sleeves (`mixed_portfolios.evaluate_mixed`, #1709). No registered portfolio holds two kinds yet, so this is the first run of that path in the registry.

## The mechanism

Inverse-volatility weights give each sleeve a share in inverse proportion to its recent volatility, so each sleeve adds about the same risk when the correlations are low. Asness, Frazzini and Pedersen (2012) argue that safer assets earn more for their risk, because many investors won't use leverage, so a book that gives each asset equal risk earns a higher Sharpe ratio than one that gives equal capital. The six sleeves trade separate premia: the equity premium with less risk in volatile months, high-yield credit when rates or financial conditions ease, the euro–dollar carry, and a mispricing in football odds. Their returns should have low correlation. Each sleeve holds bills when it holds no position, so its excess return is near 0 then, and its volatility is low.

Who loses: for the high-yield sleeves, holders who sell credit when conditions tighten late; for the carry sleeves, the side that pays carry; for the football sleeve, the bookmaker, if the overreaction is real. Inverse volatility itself takes money from no one. It is a way to combine the sleeves.

## The sources

- Asness, Frazzini and Pedersen (2012), reviewed in `docs/literature/leverage-aversion-risk-parity.md`, for weights in proportion to 1 over volatility.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`, for the cost of estimation error in weights. Inverse volatility reads no correlations, so it has less of that error than a mean–variance weight.
- Each member's own sources, in its write-up.

The portfolio spec has no `source`. The members split their own runs at their sources' dates.

## What the dependency graph says

No member's ticker has a research report in `docs/tickers/` (HYG, SPY and EURUSD have none), so no report's section 4 bears on this. One member rests on a graph edge: `hyg-uk-rate-easing` uses the edge from FRED's IR3TIB01GBM156N to HYG, at a lag of five months with a negative sign, in the build as of 2020-01-01. The portfolio uses that edge only through that member. It adds no edge of its own.

## The exact rule

- Strategies: the six members above, each run alone by its kind. The football member runs through the betting replay, and the five price members through the price harness, each on its own recorded market.
- Each sleeve is a share of one bankroll. A sleeve's idle cash earns the three-month bill rate.
- Weighting: `inverse_volatility`, with `window: 252`. Each sleeve's weight is in inverse proportion to the volatility of its last 252 daily returns less the bill rate. Until 252 returns are known, the weights are equal.
- Rebalance: once each week, the finest horizon of the members.
- Benchmark: cash, the three-month bill rate.

The value 252 is chosen here, before the test, as one year of daily periods, the value most of the registry's daily windows use. No other value is tried.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash from +0.2 to +0.5, below that of `volatility-managed-spy` alone. Four of the six members have a Sharpe ratio over cash near or below 0. Inverse volatility gives more weight to the calm sleeves, and the calmest are the ones that hold bills most of the time, not the ones that earn the most. The football sleeve is the most volatile, so it should get a small weight, but its losses are large. The verdict is very likely `rejected`.

Refuted if the Sharpe ratio over cash is at or below that of the best member alone on the portfolio's calendar, which the run reports as each sleeve's `sharpe over cash`. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.
