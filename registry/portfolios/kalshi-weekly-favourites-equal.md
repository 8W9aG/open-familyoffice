# Kalshi favourites on three event calendars, with equal weights

Draw `draw-1203211747`: an explore draw for a weekly portfolio in the prediction markets market, with `equal` weighting suggested and `kalshi-gdp-favourites` among the suggested strategies. This thesis is committed before any test.

Two limits of the harness and the registry shape this portfolio:

1. **No price strategy can join.** The harness can't hold contract strategies and price strategies in one portfolio (`betting_portfolios.held_kind`). The suggested `g10-fx-momentum-3m` trades FX prices, and `football-favourites-pinnacle-value` bets on football, not on event contracts. The portfolio holds Kalshi contract strategies only.
2. **One prediction-markets strategy has a weekly horizon.** A portfolio has no horizon of its own: it rebalances at the finest horizon of its members (`schedule.finest`). `kalshi-fed-final-week-favourites` is the only weekly prediction-markets strategy, so it sets the weekly rebalance. The other two members are monthly and quarterly. The suggested `kalshi-hourly-dip-buy` is hourly, so it would make the portfolio hourly, and it doesn't join.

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
