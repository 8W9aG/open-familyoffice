# The broadest rule of each of three football families, with inverse-volatility weights

Draw `draw-1212055634`: a revise draw for `football-three-rules-invvol`, a weekly-horizon draw in the sports betting market. This thesis was written before any test.

## What failed

`football-three-rules-invvol` was rejected. After the 2026-12-06 rerun (#1443), its Sharpe ratio over cash was −0.07 a year, from 2000 to 2026. Its write-up and that rerun give two causes:

- **No member has an edge.** In the rerun's record, the sleeves' Sharpe ratios over cash were −0.06 (`football-odds-dispersion`), −0.04 (`football-promoted-away-start`) and −0.11 (`football-relegation-sensitive-games`). A weighting can't add an edge that the members don't have. Three weightings of these members (HRP, 1/N and inverse volatility) were all rejected.
- **The sleeves bet too few times.** `football-relegation-sensitive-games` has 106 bets in 26 years, and `football-odds-dispersion` 598. The bets come in bursts, so a volatility over 500 match dates is a poor estimate of a sleeve's risk, and the sleeves' Sharpe ratios are noisy.

## The claim

Take each of the three families of `football-three-rules-invvol`, and in place of its root rule, hold the member of that family with the most bets. With the same inverse-volatility weights, the portfolio's Sharpe ratio over cash is above the −0.07 of `football-three-rules-invvol`, and above 0.

## The mechanism

Each family's later revisions ran the same idea on more divisions. More divisions give more bets, so a sleeve's mean return and volatility are measured with less noise, and its bets come in fewer bursts. With more bets, a sleeve that has a small edge shows it, and inverse volatility can give it a fair share of the risk.

The edges, if any, are those of the member rules, and the bookmakers whose prices they beat lose to them:

- `football-odds-dispersion-all-divisions` (Kaunitz, Zhong and Kreiner 2017): back the best price when it is above the bookmakers' mean probability less a margin. A bookmaker whose price lags the market loses.
- `football-relegation-desired-result` (Elaad, Kantor and Krumer 2018): on the last day, back the result that a team fighting relegation needs against a team with nothing to play for. A bookmaker who doesn't price the gap in incentive loses.
- `football-promoted-away-start`: back promoted teams away in their first nine matches. Its family has no other member, so it stays.

## The selection rule, and its hindsight

The rule is: in each family, the member with the most bets in its record. It is not the member with the best Sharpe ratio:

| Family | Members, with bets | Chosen |
| --- | --- | --- |
| `football-odds-dispersion` | the root, 598; `-all-divisions`, 1,962 | `football-odds-dispersion-all-divisions` |
| `football-relegation-sensitive-games` | the root, 106; `-second-divisions`, 40; `football-relegation-desired-result`, 178 | `football-relegation-desired-result` |
| `football-promoted-away-start` | the root, 608 | `football-promoted-away-start` |

The writer saw the members' full-sample records before this thesis, so the choice carries hindsight. In the odds-dispersion family, the broadest member is also the member with the best Sharpe ratio (+0.35 against −0.06). In the relegation family, it is not: `-second-divisions` had +0.13 and `football-relegation-desired-result` +0.04. Each member was itself a trial of its family. The portfolio's deflated Sharpe ratio counts 1 trial, because a portfolio spec has no `family` (#1554). So treat a pass with care.

## The sources

- `football-three-rules-invvol` and its rerun on 2026-12-06: the sleeves' Sharpe ratios and the bet counts above.
- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: with equal correlations, the equal-risk-contribution portfolio is the inverse-volatility portfolio. Their tests use asset classes, not bets. They give no date that splits this rule's sample, so the spec has no `source`.
- The members' own sources: Kaunitz, Zhong and Kreiner (2017), and Elaad, Kantor and Krumer (2018). Each is cited in its member's write-up.

## What the dependency graph says

Nothing. The members bet on football matches from football-data's tables, which are not tickers in the dependency graph, and no rule uses a graph edge.

## The exact rule

- Strategies: `football-odds-dispersion-all-divisions`, `football-promoted-away-start` and `football-relegation-desired-result`, each run with its own parameters, on its own divisions, by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve. On a date when a member doesn't bet, its sleeve earns the bill rate.
- Weighting: `inverse_volatility` with `window: 500`, as in `football-three-rules-invvol`. Each sleeve's weight is 1/σ of its last 500 returns less the bill rate, scaled so the weights sum to 1. A sleeve whose last 500 excess returns don't vary gets 0. Before 500 dates are known, the weights are equal.
- Rebalance: at the first date of each ISO week.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash near +0.15 a year. With equal risk on close to uncorrelated sleeves, the portfolio's Sharpe ratio is close to the sum of the sleeves' Sharpe ratios over √3: (+0.35 + 0.04 − 0.04) / √3 ≈ +0.20. The weights will not give equal risk, as the old unit's did not, so the result will be lower. The position check will fail again, because each sleeve stakes about 1% a bet and the mean exposure stays near 0. So the unit will not be a candidate.

Refuted if the Sharpe ratio over cash is at or below 0 a year. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.
