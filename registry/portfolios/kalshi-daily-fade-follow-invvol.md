# Fade and follow a day's Kalshi flow, with GDP favourites, under inverse-volatility weights

Draw `draw-1203185151`: an explore draw for a daily portfolio in the prediction markets market, with `inverse_volatility` weighting suggested and `kalshi-gdp-favourites` and `sp100-attention` among the suggested strategies. This thesis is committed before any test.

How the members are chosen: every prediction-markets strategy whose registered horizon is daily, and the suggested `kalshi-gdp-favourites`. The rule reads no result. Two strategies have a daily horizon: `kalshi-daily-reversal` and `kalshi-large-taker-follow`. So the portfolio rebalances each day, the finest horizon of its members (`schedule.finest`). The suggested `sp100-attention` trades S&P 100 stock prices, and the harness can't hold contract strategies and price strategies in one portfolio (`betting_portfolios.held_kind`). So it doesn't join. The hourly Kalshi rules don't join, because they would make the portfolio hourly.

## In brief

- **Claim:** Inverse-volatility weights on Kalshi's two daily flow rules and its GDP favourites rule give a Sharpe ratio over cash above that of the best member alone.
- **Rule:** Hold the fade, follow and GDP favourites rules as sleeves of one bankroll, each weighted by the inverse of its last 250 days' volatility, set again each day.
- **Result:** Sharpe -0.43 and +2.5% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 5.2%; rejected.

## The claim

Inverse-volatility weights on the two daily Kalshi flow rules and the GDP favourites rule give a Sharpe ratio over cash above that of the best member alone.

## The mechanism

The three rules take opposite or unrelated sides of Kalshi's prices:

- **`kalshi-daily-reversal`** buys against a day's price move of 10c or more in Fed, CPI and payrolls markets. Its premise is that traders overreact (Sung et al. 2019).
- **`kalshi-large-taker-follow`** buys the side that a day's large taker trades bought in the same markets. Its premise is that large traders are informed (Easley and O'Hara 1987).
- **`kalshi-gdp-favourites`** buys the 85c to 97c side of GDP markets in their last three weeks. Its premise is the favourite–longshot bias (Bürgi, Deng and Whelan 2025) and that the advance estimate of GDP is mostly known from monthly data before it is published.

Large taker trades usually move the price. So the fade rule often bets against the side that the follow rule buys, and in the members' recorded runs their daily excess returns over cash correlate at −0.15. The GDP rule bets on other markets at other times, and correlates at −0.04 and +0.01 with the two flow rules. With low or negative correlations, a mix has a lower volatility than its members. Inverse-volatility weights give each sleeve about the same risk, so that the most volatile sleeve, the fade rule, doesn't take the most risk.

Who loses: the counterparties whose prices the rules beat, if the rules beat any. The fade rule wins from traders who overreact. The GDP rule wins from takers who buy longshots. The follow rule wins from those who trade against informed flow. The fade and follow rules can't both win on the same move, so the portfolio is in part a bet on which premise holds more often, and it pays Kalshi's taker fee on both sides of it.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`, and the repo's `inverse-volatility` portfolio, for weights in inverse proportion to volatility. No source of this weighting is about event contracts, so the spec has no `source` and the run has no split at a source's date.
- The members' sources: Sung et al. (2019), Easley and O'Hara (1987), and Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`.
- The members' own recorded runs (`backtests/<id>.json`), from 2 July 2021 to 3 December 2026. Their Sharpe ratios over cash are +0.30 (`kalshi-daily-reversal`), −0.91 (`kalshi-large-taker-follow`) and −0.05 (`kalshi-gdp-favourites`). Their volatilities are 11.2%, 7.0% and 2.3% a year. Each member is rejected alone.

## The exact rule

- Strategies: `kalshi-daily-reversal`, `kalshi-large-taker-follow` and `kalshi-gdp-favourites`. Each is run alone with its own parameters, on its own series, by the contract replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve. A sleeve's idle cash earns the three-month bill rate.
- Weighting: `inverse_volatility`, each sleeve's weight in inverse proportion to the standard deviation of its last 250 daily returns less the bill rate.
- Rebalance: each day, the finest horizon of the members.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: with the members' full-sample volatilities, the weights are about 13% to the fade rule, 21% to the follow rule and 65% to the GDP rule. With the members' excess returns over cash (+2.9%, −6.7% and −0.1% a year), that gives an excess of about −1.1% a year. Low correlations can't turn a negative mean positive. So the most likely result is a Sharpe ratio over cash below 0, below the best member's +0.30, and the verdict `rejected`.

Refuted if the Sharpe ratio over cash is at or below +0.30 a year, the best member's. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.

## The result

The test: `scripts/backtest_portfolios.py --betting kalshi-daily-fade-follow-invvol --store <folder>`, one run, through the contract-portfolio harness (`betting_portfolios.evaluate_contracts`). The store held the stored Kalshi pull that the members read and FRED's three-month bill rate (DTB3). The run has 1,981 daily periods, from 2 July 2021 to 3 December 2026, and 662 bets in all. On average the weights were 13.9% to `kalshi-daily-reversal`, 20.4% to `kalshi-large-taker-follow` and 65.7% to `kalshi-gdp-favourites`, close to the weights that the thesis expected.

| | Sharpe over cash | Excess a year | Share of the portfolio's risk |
| --- | --- | --- | --- |
| The portfolio | −0.43 | −1.2% | |
| `kalshi-daily-reversal` | +0.30 | +2.9% | 38% |
| `kalshi-gdp-favourites` | −0.05 | −0.1% | 29% |
| `kalshi-large-taker-follow` | −0.91 | −6.7% | 33% |

The portfolio returned +2.48% a year against bills' +3.73%, with a volatility of 2.7% a year and a drawdown of 5.2%. Its verdict is **rejected**:

- The deflated Sharpe ratio is 0.16, below the level of 0.95, over 1 trial.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over cash after costs and tax is below 0.
- The position check fails: the mean gross exposure is 0.90%, under the least of 1%. The GDP sleeve, which has two thirds of the bankroll, holds a contract on about a fifth of the days, so the portfolio holds mostly cash.

**The thesis did not hold.** The Sharpe ratio over cash, −0.43, is below the best member's +0.30, and below 0. The result is the one that the thesis expected: an excess of −1.2% a year against the −1.1% expected. The correlations were low, as the mechanism said: −0.15 between the fade and follow rules, and −0.04 and +0.01 between each of them and the GDP rule. Inverse-volatility weights gave the three sleeves close to equal shares of the risk. But equal risk on a large loser and a smaller winner loses. The follow rule's −6.7% a year on a fifth of the bankroll costs more than the fade rule's +2.9% a year on a seventh earns. The fade and follow rules did not cancel each other. A correlation of only −0.15 says that they seldom bet on the same move, and each pays Kalshi's taker fee on its own bets.

## What it had to do without

- **A source date.** No `source`, so there is no split after a source's date.
- **Price strategies.** The harness can't mix contract and price strategies in one portfolio, so the suggested `sp100-attention` could not join.
- **Order books.** Each member reads last trades, not quotes, and fills at a later taker trade on its side. Many orders find none, so each sleeve holds less than its rule asks. That is the members' limit, and the portfolio's: see `wanted` in the spec.

## Literature issues

None opened. Sung et al. (2019) has #1743, and Easley and O'Hara (1987) has #1732. Maillard, Roncalli and Teïletche (2010) and Bürgi, Deng and Whelan (2025) are already reviewed in `docs/literature/`.
