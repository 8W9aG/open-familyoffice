# Kalshi favourites on three event calendars, with equal weights

Draw `draw-1203211747`: an explore draw for a weekly portfolio in the prediction markets market, with `equal` weighting suggested and `kalshi-gdp-favourites` among the suggested strategies. This thesis is committed before any test.

Two limits of the harness and the registry shape this portfolio:

1. **No price strategy can join.** The harness can't hold contract strategies and price strategies in one portfolio (`betting_portfolios.held_kind`). The suggested `g10-fx-momentum-3m` trades FX prices, and `football-favourites-pinnacle-value` bets on football, not on event contracts. The portfolio holds Kalshi contract strategies only.
2. **One prediction-markets strategy has a weekly horizon.** A portfolio has no horizon of its own: it rebalances at the finest horizon of its members (`schedule.finest`). `kalshi-fed-final-week-favourites` is the only weekly prediction-markets strategy, so it sets the weekly rebalance. The other two members are monthly and quarterly. The suggested `kalshi-hourly-dip-buy` is hourly, so it would make the portfolio hourly, and it doesn't join.

## In brief

- **Claim:** Equal shares of Kalshi's three favourite rules, one each for Fed, CPI and payrolls, and GDP markets, beat the best member's Sharpe ratio over cash.
- **Rule:** Hold the three favourite rules as sleeves of one bankroll, a third each, set again each week.
- **Result:** Sharpe −0.47 and +3.0% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 3.8%; rejected.

## The claim

Equal shares of the three Kalshi favourite–longshot rules, one for each event calendar (Fed decisions, CPI and payrolls releases, and GDP advance estimates), give a Sharpe ratio over cash above that of the best member alone.

## The mechanism

Bürgi, Deng and Whelan (2025) find that on Kalshi, cheap contracts win too rarely and dear ones slightly too often. Each member buys the favourite side near the close of one kind of market:

- `kalshi-fed-final-week-favourites`: in each Fed decision market that closes within 7 days, yes at 80c to 97c or no at 3c to 20c, with 2% of the bankroll.
- `kalshi-macro-favourites`: in each CPI and payrolls market that closes within 7 days, yes at 85c to 97c or no at 3c to 15c, with 2% of the bankroll.
- `kalshi-gdp-favourites`: in each GDP market that closes within 21 days, yes at 85c to 97c or no at 3c to 15c, with 5% of the bankroll.

The three calendars seldom fall in the same week: eight FOMC decisions a year, monthly CPI and payrolls, and a quarterly GDP advance estimate. The risk of a favourite rule is a rare loss of nearly the whole stake when the favourite loses. Losses in different markets on different dates should be close to independent. So the bet is that the three sleeves' excess returns have low correlation, and that one bankroll across the three calendars spreads these rare losses.

The losers are the takers who buy longshots: the paper finds that takers lose much more than makers, and most of all at low prices.

## The sources

- Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`, for the favourite–longshot bias on Kalshi. All three members rest on it.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`, for 1/N. Its tests are on stock and index portfolios, not on event contracts.
- The members' own recorded runs (`backtests/<id>.json`), from 2021 to 2026. Their Sharpe ratios over cash are +0.28 (`kalshi-fed-final-week-favourites`), −0.05 (`kalshi-gdp-favourites`) and −0.63 (`kalshi-macro-favourites`). Each member is rejected alone.

The portfolio spec has no `source`. The members already split their own runs at their sources' dates, and a split of the mix at the paper's date would say nothing more about the weighting.

## The exact rule

- Strategies: `kalshi-fed-final-week-favourites`, `kalshi-gdp-favourites` and `kalshi-macro-favourites`. Each is run alone with its own parameters, on its own series, by the contract replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve. A sleeve's idle cash earns the three-month bill rate.
- Weighting: `equal`, a third to each sleeve, with no window.
- Rebalance: once each week, the finest horizon of the members. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the members' excess returns over cash are about +0.3%, −0.1% and −2.1% a year, so their mean is about −0.6% a year. Diversification can't turn a negative mean positive. So the most likely result is a Sharpe ratio over cash below 0, below the best member's +0.28, and the verdict `rejected`. The claim holds only if the sleeves' losses offset each other more than the mean suggests, which needs a negative correlation that the mechanism does not predict.

Refuted if the Sharpe ratio over cash is at or below +0.28 a year, the best member's. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.

## The result

The test: `scripts/backtest_portfolios.py --betting kalshi-weekly-favourites-equal`, one run, through the contract-portfolio harness (`betting_portfolios.evaluate_contracts`). The store held the stored Kalshi pull that the members read (`KXFED`, `KXCPI`, `KXPAYROLLS` and `KXGDP`) and FRED's three-month bill rate (DTB3). The run has 1,981 daily periods, from 2 July 2021 to 3 December 2026, and 573 bets in all. Each sleeve kept a third of the bankroll, from 33.330% to 33.335% on average.

| | Sharpe over cash | Excess a year | Share of the portfolio's risk |
| --- | --- | --- | --- |
| The portfolio | −0.47 | −0.65% | |
| `kalshi-fed-final-week-favourites` | +0.28 | +0.23% | 4% |
| `kalshi-gdp-favourites` | −0.05 | −0.12% | 32% |
| `kalshi-macro-favourites` | −0.63 | −2.05% | 64% |

The portfolio returned +3.0% a year against bills' +3.7% a year, with a volatility of 1.4% a year and a drawdown of 3.8%. Its verdict is **rejected**:

- The deflated Sharpe ratio is 0.11, below the level of 0.95, over 1 trial.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over cash after costs and tax is below 0.
- The position check fails: the mean gross exposure is 0.46%, under the least of 1%. The members stake 2% to 5% of a sleeve on each bet, and are out of the market on most days, so the portfolio holds mostly cash.

**The thesis did not hold.** The Sharpe ratio over cash, −0.47, is below the best member's +0.28, and below 0. The result is the one that the thesis expected. The mechanism's part about dates held: the correlations of the members' daily excess returns are from +0.004 to +0.041, and of their weekly sums from +0.012 to +0.083, so the three calendars are close to independent bets. But the members' mean excess is −0.65% a year, and independence can't make a negative mean positive. The CPI and payrolls sleeve, the member with the most bets and the largest loss, gives 64% of the risk. The Fed sleeve, the only member with an excess above 0, gives 4%, because it bets on the fewest days (190 of 1,981).

## What it had to do without

- **Price strategies.** The harness can't mix contract and price strategies in one portfolio, so the suggested `g10-fx-momentum-3m` could not join.
- **A finer member.** The only finer prediction-markets strategy, `kalshi-hourly-dip-buy`, is hourly, and would have made the portfolio hourly, against the draw.
- **Order books.** Each member reads last trades, not quotes. That is the members' limit, and the portfolio's: see `wanted` in the spec.
- **A source date.** No `source`, so there is no split after a source's date.

## Literature issues

None opened. Bürgi, Deng and Whelan (2025) and DeMiguel, Garlappi and Uppal (2009) are already reviewed in `docs/literature/`.
