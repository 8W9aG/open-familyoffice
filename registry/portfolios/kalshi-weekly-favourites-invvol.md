# Kalshi favourites on three event calendars, with inverse-volatility weights

Draw `draw-1209171555`: a revise draw for a weekly portfolio in the prediction markets market, on `kalshi-weekly-favourites-equal`. This thesis is committed before any test.

This portfolio is a revision of `kalshi-weekly-favourites-equal`, a new trial in its family. That portfolio stays published with its verdict, rejected. A portfolio spec has no `family` field yet (#1554), so the harness counts this run as 1 trial. The family has 2 trials: the equal weights and these.

## The claim

The three Kalshi favourite rules of `kalshi-weekly-favourites-equal`, held with weights in inverse proportion to each sleeve's trailing volatility, give a Sharpe ratio over cash above that of the equal-weight portfolio, −0.47.

## What failed, and what this revision changes

The equal-weight portfolio had a Sharpe ratio over cash of −0.47. Its sleeves' returns were close to independent: the correlations of their daily excess returns were +0.004 to +0.041. So the date part of the mechanism held. But equal capital did not give equal risk:

- `kalshi-macro-favourites` (CPI and payrolls), Sharpe over cash −0.63, gave 64% of the risk.
- `kalshi-gdp-favourites`, Sharpe over cash −0.05, gave 32%.
- `kalshi-fed-final-week-favourites`, Sharpe over cash +0.28, gave 4%.

This revision changes only the weighting: `inverse_volatility` in place of `equal`. Each sleeve's weight is in inverse proportion to the volatility of its last 250 daily returns less the bill rate, which is about one year. The members, their parameters and the weekly rebalance stay the same.

With independent sleeves, equal risk gives each sleeve about a third of the risk. So the Fed sleeve's share rises and the CPI and payrolls sleeve's share falls.

**This change uses hindsight.** The risk shares come from the equal-weight run. The revision counts as a second trial in the family for this reason.

## The mechanism

Bürgi, Deng and Whelan (2025) find a favourite–longshot bias on Kalshi: cheap contracts win too rarely, and dear ones slightly too often. Each member buys the favourite side near the close of one kind of market, so each sleeve's risk is a rare loss of most of its stake. The sleeves bet on different dates. 1/N in capital is not 1/N in risk when one sleeve bets on many more days and with larger stakes than another. Inverse-volatility weights spread the risk. They do not change the sleeves' own edges.

The losers are the takers who buy longshots, as in the paper.

## The sources

- Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`, for the favourite–longshot bias on Kalshi.
- `docs/literature/optimal-versus-naive-diversification.md` (DeMiguel, Garlappi and Uppal, 2009) for the comparison of 1/N with weights estimated from data. Its tests are on stock and index portfolios, not on event contracts. It finds that weights estimated from data seldom beat 1/N out of sample. Inverse volatility estimates no means and no correlations, which is the case where the error of estimation is least.
- The members' recorded runs (`backtests/<id>.json`) and the equal-weight portfolio's write-up, from 2021 to 2026.

The spec has no `source`. The members split their own runs at their sources' dates.

## The exact rule

- Strategies: `kalshi-fed-final-week-favourites`, `kalshi-gdp-favourites` and `kalshi-macro-favourites`, each with its own parameters, by the contract replay.
- Each sleeve is a share of one bankroll. A sleeve's idle cash earns the three-month bill rate.
- Weighting: `inverse_volatility`, window 250 daily bars. A sleeve with no spread in its window gets weight 0. When no sleeve has spread, the weights are equal.
- Rebalance: once each week, the finest horizon of the members.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: with three independent sleeves of equal risk, the portfolio's Sharpe ratio is near the sum of the members' Sharpe ratios divided by √3: (+0.28 − 0.05 − 0.63)/√3 ≈ −0.23. That is above −0.47, but below 0. So the most likely verdict is `rejected`, and the position check is likely to fail again, because the Fed sleeve, which gets more weight, is out of the market on most days.

The claim holds if the Sharpe ratio over cash is above −0.47. It is refuted if the Sharpe ratio over cash is at or below −0.47. The portfolio is a candidate only if its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.
