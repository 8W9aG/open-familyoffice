# Eight daily Kalshi rules with equal weights

Draw `draw-1203160918`: an explore draw for a daily portfolio in the prediction markets market, with `equal` weighting suggested and `fomc-eurusd-dollar-short` and `kalshi-ladder-arbitrage` among the suggested strategies. This thesis is committed before any test.

Two limits of the harness and the registry shape this portfolio:

1. **No price strategy can join.** The harness can't hold contract strategies and price strategies in one portfolio (`betting_portfolios.held_kind`). `fomc-eurusd-dollar-short` trades EURUSD prices, so the portfolio can't hold it. It holds contract strategies only.
2. **No prediction-markets strategy has a daily horizon.** A portfolio has no horizon of its own: it rebalances at the finest horizon of its members (`schedule.finest`). Eight Kalshi rules decide once each day in the contract replay (`event_replay.step_of`), but their registered horizons are monthly or quarterly. The ninth, `kalshi-hourly-dip-buy`, decides each hour. So the portfolio holds the eight rules that decide daily, and its sleeves rebalance monthly, the finest of the eight horizons. The draw's daily horizon is met by the members' daily decisions, not by the rebalance.

## In brief

- **Claim:** Equal shares of the eight Kalshi contract rules that decide each day give a Sharpe ratio over cash above that of the best member alone.
- **Rule:** Hold eight Kalshi Fed, CPI and payrolls rules as sleeves of one bankroll, an eighth each, set again at the start of each month.
- **Result:** Sharpe -0.08 and +3.6% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 2.1%; rejected.

## The claim

Equal shares of the eight Kalshi contract rules that decide each day give a Sharpe ratio over cash above that of the best member alone.

## The mechanism

The eight rules use four different effects on the same Kalshi Fed, CPI and payrolls markets:

- **The favourite–longshot bias:** `kalshi-macro-favourites`, `kalshi-fed-far-favourites`, `kalshi-fed-long-dated-favourites` and `kalshi-fed-favourites-maker` buy the favourite side.
- **Ladder arbitrage:** `kalshi-ladder-arbitrage` and `kalshi-strike-ladder-arbitrage` buy the two sides of a ladder whose prices are out of order.
- **Momentum:** `kalshi-momentum` buys the side whose price moved 15c or more in a week.
- **Fading taker flow:** `kalshi-taker-flow-fade` buys the side that takers did not crowd into.

Each rule bets rarely, with 2% of its sleeve a contract, and holds to the payout. The rules bet on different markets at different times, on different signals. So their excess returns over cash should have low correlations. If they have, 1/N lowers the volatility of the mix more than it lowers its mean, and its Sharpe ratio over cash can be higher than that of each member.

DeMiguel, Garlappi and Uppal (2009) find that, out of sample, 1/N usually has a higher Sharpe ratio than optimised weights, because the estimation error costs more than the optimisation gains. Each Kalshi sleeve has few bets and about five years of returns, so the estimation error of any optimised weight is large here. 1/N reads no mean, no variance and no correlation.

Who loses: the counterparties whose prices the rules beat, if they beat any: according to Bürgi, Deng and Whelan (2025), mostly takers who buy longshots. The portfolio adds no edge. It only spreads the members' edges.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`, for 1/N. Its tests are on stock and index portfolios, not on event contracts. The review gives no sample end of the published paper, so the spec has no `source`: a split at a date from stock data says nothing about these rules.
- Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`, for the losses of Kalshi's takers that several members bet against.
- The members' own recorded runs (`backtests/<id>.json`), from 2021 to 2026, with Sharpe ratios over cash from −0.63 (`kalshi-macro-favourites`) to +0.40 (`kalshi-taker-flow-fade`). Each member is rejected alone.

## The exact rule

- Strategies: `kalshi-fed-far-favourites`, `kalshi-fed-favourites-maker`, `kalshi-fed-long-dated-favourites`, `kalshi-ladder-arbitrage`, `kalshi-macro-favourites`, `kalshi-momentum`, `kalshi-strike-ladder-arbitrage` and `kalshi-taker-flow-fade`. Each is run alone with its own parameters, on its own series, by the contract replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve. A sleeve's idle cash earns the three-month bill rate.
- Weighting: `equal`, an eighth to each sleeve, with no window.
- Rebalance: at the first date of each month, the finest horizon of the members. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the members' mean excess return over cash is about −0.2% a year (from +1.7% for `kalshi-taker-flow-fade` to −2.1% for `kalshi-macro-favourites`). Diversification can't turn a negative mean positive. So the most likely result is a Sharpe ratio over cash near 0, below the best member's +0.40, and the verdict `rejected`.

Refuted if the Sharpe ratio over cash is at or below +0.40 a year, the best member's. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.

## The result

The test: `scripts/backtest_portfolios.py --betting kalshi-daily-rules-equal`, one run, through the contract-portfolio harness (`betting_portfolios.evaluate_contracts`). The store held the stored Kalshi pull that the members read and FRED's three-month bill rate (DTB3). The run has 1,981 daily periods, from 2 July 2021 to 3 December 2026, and 1,985 bets in all. Each sleeve kept about an eighth of the bankroll, from 12.49% to 12.51% on average.

| | Sharpe over cash | Excess a year |
| --- | --- | --- |
| The portfolio | −0.08 | −0.15% |
| `kalshi-taker-flow-fade` | +0.40 | +1.65% |
| `kalshi-fed-long-dated-favourites` | +0.35 | +0.84% |
| `kalshi-momentum` | +0.07 | +0.62% |
| `kalshi-fed-far-favourites` | +0.01 | +0.02% |
| `kalshi-strike-ladder-arbitrage` | +0.00 | +0.00% |
| `kalshi-ladder-arbitrage` | −0.12 | −0.39% |
| `kalshi-fed-favourites-maker` | −0.48 | −1.58% |
| `kalshi-macro-favourites` | −0.63 | −2.05% |

The portfolio returned +3.58% a year against bills' +3.73%, with a volatility of 1.7% a year and a drawdown of 2.1%. Its verdict is **rejected**:

- The deflated Sharpe ratio is 0.43, below the level of 0.95, over 1 trial.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over cash after costs and tax is below 0.
- The position check passes: the mean gross exposure is 2.33%.

**The thesis did not hold.** The Sharpe ratio over cash, −0.08, is below the best member's +0.40, and below 0. The result is the one that the thesis expected. The members' mean excess is −0.11% a year, and diversification can't make a negative mean positive. The diversification was also smaller than the mechanism assumed. The mean correlation of the members' daily excess returns is +0.08, but the three Fed favourite rules correlate from +0.66 to +0.77 with each other, and the two ladder rules at +0.54. So the eight sleeves are closer to five independent bets. `kalshi-momentum` gives 48% of the portfolio's risk, because it bets most and its bets are far from the favourite prices.

## What it had to do without

- **A daily rebalance.** No prediction-markets strategy has a daily horizon, so the sleeves rebalance monthly. With equal weights and sleeves that hold mostly cash, the mean weights stayed within 0.02 points of an eighth. So a daily rebalance would change little.
- **Price strategies.** The harness can't mix contract and price strategies in one portfolio, so the suggested `fomc-eurusd-dollar-short` could not join.
- **Order books.** Each member reads last trades, not quotes. That is the members' limit, and the portfolio's: see `wanted` in the spec.
- **A source date.** No `source`, so there is no split after a source's date.

## Literature issues

None opened. DeMiguel, Garlappi and Uppal (2009) and Bürgi, Deng and Whelan (2025) are already reviewed in `docs/literature/`.
