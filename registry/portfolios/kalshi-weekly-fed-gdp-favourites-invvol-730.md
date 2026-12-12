# Kalshi favourites on the Fed and GDP calendars, with inverse volatility over two years

Draw `draw-1212041321`: a revise draw for a weekly portfolio in the prediction markets market, on `kalshi-weekly-favourites-equal`. This thesis is committed before any test.

This is the fourth trial in the family of `kalshi-weekly-favourites-equal`. The earlier three are `kalshi-weekly-favourites-equal` (Sharpe ratio over cash −0.47), `kalshi-weekly-favourites-invvol` (−0.12) and `kalshi-weekly-fed-gdp-favourites-invvol` (+0.14). All three are rejected. A portfolio spec can't name its family yet (#1554), so the harness counts 1 trial, not 4.

## The claim

With the Fed and GDP favourite rules as sleeves, inverse-volatility weights read over the last 730 daily returns, in place of 250, give a Sharpe ratio over cash above the +0.14 of `kalshi-weekly-fed-gdp-favourites-invvol`.

## What failed in the last trial

The write-up of `kalshi-weekly-fed-gdp-favourites-invvol` gives this reason. Inverse volatility did not give equal risk. The GDP sleeve, whose edge is about 0, gave 67% of the risk, with a mean weight of 42%, "because its past volatility understates the size of its rare losses".

The window is the cause that this trial tests. The portfolio has one period each calendar day (1,988 periods from July 2021 to December 2026). So 250 periods are about eight months. Eight months hold two or three GDP advance estimates, and the GDP sleeve buys favourites in each GDP market's last 21 days only. A window with no GDP favourite loss in it gives the sleeve a low volatility, so a large weight, at the time when its next rare loss comes. A window of 730 periods is two years: about eight GDP markets and sixteen Fed decisions. That is more of each sleeve's rare losses in each estimate.

## The mechanism

The mechanism of the members is unchanged. Bürgi, Deng and Whelan (2025) find that on Kalshi, cheap contracts win too rarely and dear ones slightly too often, and that takers who buy longshots lose the most. Each member buys the favourite side near the close:

- `kalshi-fed-final-week-favourites`: in each Fed decision market that closes within 7 days, yes at 80c to 97c or no at 3c to 20c, with 2% of the sleeve.
- `kalshi-gdp-favourites`: in each GDP market that closes within 21 days, yes at 85c to 97c or no at 3c to 15c, with 5% of the sleeve.

A favourite rule earns a small gain on most bets and loses nearly its whole stake on a few. Its daily returns are skewed to the left, and a short sample of them seldom holds a loss. Risk weights read from a sample that holds more of the losses put less weight on the sleeve whose losses are larger and rarer. In the last trial, that sleeve was GDP. If the longer window moves weight from GDP to Fed, the portfolio's edge moves toward the Fed sleeve's, the only member with an excess over cash above 0 (+0.28 alone).

## The sources

- Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`, for the favourite–longshot bias on Kalshi.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`, for the estimation error of weights from short windows: their main result is that the error in estimated moments loses more than optimal weights gain. A longer window cuts that error.
- The family's recorded runs, listed above.

The portfolio spec has no `source`. The members split their own runs at their sources' dates.

## What the dependency graph says

Nothing. The members trade Kalshi contracts, which are not registered tickers with a research report, and the graph has no edges into them. The thesis uses no edge.

## The exact rule

- Strategies: `kalshi-fed-final-week-favourites` and `kalshi-gdp-favourites`, each run alone with its own parameters by the contract replay.
- Each sleeve is a share of one bankroll. A sleeve's idle cash earns the three-month bill rate.
- Weighting: `inverse_volatility`, with `window: 730`. Each sleeve's weight is in inverse proportion to the volatility of its last 730 daily returns less the bill rate. Until 730 returns are known, the weights are equal (`portfolio_weights.from_returns`), so from July 2021 to about July 2023 each sleeve has a half.
- Rebalance: once each week, the finest horizon of the members.
- Benchmark: cash, the three-month bill rate.

The window is the only change from `kalshi-weekly-fed-gdp-favourites-invvol`. The value 730 is chosen here, before the test, as two years of daily periods. It is not tuned, and no other value is tried.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash from +0.10 to +0.22. The first two years have equal weights, so the GDP sleeve has more weight there than in the last trial, and that part can do worse. After that, the weights should move toward the Fed sleeve. The verdict is very likely `rejected`: the mean gross exposure was 0.26% in the last trial, under the least of 1%, and the window does not change how much the members stake.

Refuted if the Sharpe ratio over cash is at or below +0.14, the last trial's. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.
