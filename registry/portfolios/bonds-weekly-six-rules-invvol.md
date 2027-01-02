# Two high-yield rules and four other sleeves, rebalanced weekly, with inverse volatility

Draw `draw-1212051037`: an explore draw for a weekly portfolio in the bonds market. The draw named the six strategies and the weighting, and they are taken as drawn. This thesis is committed before any test.

## In brief

- **Claim:** Six sleeves on separate premia, weighted by inverse volatility, beat the best sleeve's Sharpe ratio over cash.
- **Rule:** Hold the six drawn rules as sleeves of one bankroll, each weighted by the inverse of the volatility of its last 252 periods' returns, set again each week.
- **Result:** Sharpe −0.00 and +2.1% a year, against bills' +2.6% a year, from 1993 to 2026, with a drawdown of 55%; rejected.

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

## The result

The test: `scripts/backtest_portfolios.py --betting bonds-weekly-six-rules-invvol`, one run, through the mixed-portfolio harness (`mixed_portfolios.evaluate_mixed`). The store was a scratch copy of the five price members' stored series, the football-data match tables of the six divisions and FRED's three-month bill rate (DTB3). The run has 17,949 periods, from 2 April 1993 to 11 December 2026: the union of the members' times, about 533 a year, because the football and FX sleeves have weekend periods. It placed 23,083 bets and 1,086 trades.

| | Portfolio | `volatility-managed-spy` alone | `hyg-uk-rate-easing` alone |
| --- | --- | --- | --- |
| Sharpe over cash, 1993 to 2026 | −0.02 | +0.53 | +0.25 |
| Sharpe over cash, from August 2000 | −0.36 | +0.43 | +0.26 |
| Sharpe over cash, from July 2007 (all six trade) | −0.03 | +0.55 | +0.29 |
| Return a year, 1993 to 2026 | +2.0% | | |
| Volatility a year | 9.0% | | |
| Drawdown | 55% (July 2000 to March 2009) | | |

Bills returned +2.6% a year over the whole run. The members' Sharpe ratios here are on the portfolio's calendar, from the run's own `sharpe over cash` of each sleeve.

| Member | Mean weight | Share of the risk |
| --- | --- | --- |
| `volatility-managed-spy` | 28% | 62% |
| `hyg-financial-conditions-easing` | 23% | 5% |
| `eurusd-carry-calm-fx` | 19% | 3% |
| `hyg-uk-rate-easing` | 11% | 3% |
| `eurusd-carry-real-value` | 11% | 2% |
| `football-cod-overreaction-deciles` | 7% | 25% |

The verdict is **rejected**:

- The deflated Sharpe ratio is 0.46, below the level of 0.95, over 1 trial.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over cash after costs and tax is below 0.
- The position check passes: the mean gross exposure is 30%.

**The thesis did not hold.** The Sharpe ratio over cash, −0.02, is far below the best member's +0.53 on the same calendar, and below 0. Inverse volatility did not give equal risk, and the risk went to the wrong sleeves:

- **The members start at different times.** A sleeve before its first trade earns only bills, so its excess has no spread and its weight is 0. From 1993 to August 2000, the portfolio is `volatility-managed-spy` alone, and it earns that sleeve's return. That span holds most of the portfolio's gain.
- **The football sleeve came in alone beside SPY.** From August 2000 to 2004, only `volatility-managed-spy` and the football sleeve trade. Inverse volatility over two sleeves gave the football sleeve a large share, and its bankroll lost heavily as SPY fell from 2000 to 2002. The drawdown of 55% runs from July 2000 to March 2009. Over the whole run, the football sleeve has 7% of the weight but 25% of the risk, and its contribution to the return is the largest loss of any member.
- **The calm sleeves earn nothing.** `hyg-financial-conditions-easing` and the two carry sleeves hold bills or small positions much of the time, so their volatility is low and their weights are high, 53% together, while their excess over cash is near 0 or below. This is the mechanism the thesis expected to help. Here it moved capital from the one sleeve with an edge to sleeves with none.
- **After July 2007,** when all six trade, the portfolio's Sharpe ratio over cash is still −0.03, with a drawdown of 16%. So the result is not only an effect of the staggered starts.

Inverse volatility assumes that each sleeve's return for its risk is about the same (Asness, Frazzini and Pedersen 2012 make the argument across asset classes, each with a premium). Four of these six sleeves have a Sharpe ratio over cash near or below 0, so equal risk across them dilutes the one that earns.

## What it had to do without

- **Common start dates.** The members' runs start from 1993 to 2007, so for its first 14 years the portfolio is not the six-sleeve mix that the thesis describes. The run from July 2007 shows the mix, but the weights then still carry the earlier sleeves' windows.
- **A calendar of trading days.** The union of the members' times has weekend periods from the football and FX sleeves, so a 252-period window is about six months, not one year.
- **A family for portfolios.** A portfolio spec can't name its family yet (#1554). This is the first trial of its family, so that costs nothing here.
- **A source date.** No `source`, so there is no split after a source's date.

## Literature issues

None opened. Asness, Frazzini and Pedersen (2012) and DeMiguel, Garlappi and Uppal (2009) are already reviewed in `docs/literature/`.

**Note, 2026-12-23 (#3970): the check "excess after costs and tax" is now after tax.** Before, the harness took no tax off a pool of mixed kinds of strategy, although the check's name said so. The monthly gap over bills falls from −0.0041 to −0.0687. The two euro carry sleeves held short positions, so they stay before tax. The verdict is still "rejected". The returns in the record and in the text above stay before tax.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.11% | +2.11% |
| Sharpe ratio, net | -0.005 | -0.006 |
| Maximum drawdown | -55.5% | -55.5% |
| Deflated Sharpe ratio | 0.488 | 0.487 |

The verdict does not change.
