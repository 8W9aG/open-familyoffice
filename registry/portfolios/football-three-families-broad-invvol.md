# The broadest rule of each of three football families, with inverse-volatility weights

Draw `draw-1212055634`: a revise draw for `football-three-rules-invvol`, a weekly-horizon draw in the sports betting market. This thesis was written before any test.

## In brief

- **Claim:** Holding the member with the most bets in each of three football families lifts the inverse-volatility portfolio's Sharpe ratio over cash above 0.
- **Rule:** Hold `football-odds-dispersion-all-divisions`, `football-promoted-away-start` and `football-relegation-desired-result`, weighted by inverse volatility over 500 dates, with weekly rebalancing.
- **Result:** Sharpe +0.15 and +2.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 16%; rejected.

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

## The result

The test: `scripts/backtest_portfolios.py --betting football-three-families-broad-invvol`, one run, through the betting-portfolio harness. It used football-data's matches in all thirteen staged divisions: 6,210 match dates from 2000-08-11 to 2026-05-31, about 25.8 years, with 2,748 bets in all (1,962, 608 and 178). Idle cash earns the three-month bill rate.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.785 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha. The mean excess over cash is +0.000020 a period, so that check passed. The position check failed: the mean gross exposure is 0.07%, under the least of 1%.

| Metric | This unit | `football-three-rules-invvol` (rerun 2026-12-06) | Cash |
| --- | --- | --- | --- |
| Return in all | +79.9% | +51.9% | +61.1% |
| A year | +2.30% | +1.63% | +1.87% |
| Volatility | 3.10% | 2.60% | |
| Max drawdown | −16.1% | −8.6% | |
| Sharpe ratio over cash, a year | +0.15 | −0.07 | |
| Deflated Sharpe ratio | 0.785 | 0.356 | |

| Sleeve | Bets | Sharpe over cash, a year | Mean weight | Share of risk at the mean weights | ROI a bet | Random-bet null ROI |
| --- | --- | --- | --- | --- | --- | --- |
| `football-odds-dispersion-all-divisions` | 1,962 | +0.31 | 16.6% | 43% | +4.9% | −8.3% (p = 0.001) |
| `football-promoted-away-start` | 608 | −0.04 | 14.5% | 31% | −2.1% | −9.5% (p = 0.13) |
| `football-relegation-desired-result` | 178 | +0.04 | 68.9% | 26% | +1.6% | −9.1% (p = 0.15) |

The sleeves' excess returns are close to uncorrelated, from −0.002 to +0.006.

**The thesis held.** The Sharpe ratio over cash is +0.15 a year, above 0 and above the −0.07 of `football-three-rules-invvol`, and close to the +0.15 to +0.20 expected. The gain comes from the odds-dispersion family: its broadest member has a Sharpe ratio of +0.31 against −0.06 for its root, and it beats the price-matched random-bet null with p = 0.001. Its bets beat the closing line by 9.6% on average, on the 425 bets with a closing price. The relegation sleeve moved from −0.11 to +0.04.

But the gain is not steady, and one fault of the weighting caused the largest loss:

| Span | Sharpe over cash, a year | A year | Bills, a year |
| --- | --- | --- | --- |
| 2000 to 2004 | +0.24 | +3.1% | +2.3% |
| 2005 to 2015 | −0.13 | +0.8% | +1.3% |
| 2016 to 2026 | +0.49 | +3.6% | +2.3% |
| From the 2019/20 season | +0.18 | +3.2% | +2.9% |

- **The warm-up of a new sleeve.** `football-odds-dispersion-all-divisions` places its first bet on 2005-07-29. Before that date its sleeve is cash, and it gets weight 0. A week later, its window of 500 dates has only a few days with bets, so its volatility looks small: 0.11% a date against 0.82% for `football-promoted-away-start`. Inverse volatility then gave it 58% of the bankroll, and 28% a month later. From the portfolio's peak on 2005-05-21 to its trough on 2006-02-24, which spans that sleeve's first season, the sleeve lost 55% and the portfolio lost 16.1%, its largest drawdown. The thesis said that more bets give a better estimate. That is true once the window is full of bets, but not while a sleeve starts.
- **The edge is recent.** The portfolio was below cash from 2005 to 2015, and earned its excess before 2005 and after 2016. A Sharpe ratio of +0.15 over 26 years has a standard error of about 0.2, so the result is not far from 0.

There was no `source` with a sample end, so there is no `after the source` check.

## What it did without

- **Its family's trials.** A portfolio spec has no `family` field, so the deflated Sharpe ratio counts 1 trial. It does not count the three weightings of the root members, or this change of members (#1554). The choice of members was made after the members' records were known, as the thesis says. With all the trials counted, the deflated Sharpe ratio would be lower than 0.785.
- **A warm-up for a new sleeve.** No weighting in the harness waits until a sleeve's window holds enough bets, or uses the full window's count of active dates, before it trusts the sleeve's volatility. A minimum count of bets in the window would have kept the new odds-dispersion sleeve near 0 in 2005.
- **A risk estimate from bets, not dates.** As in `football-three-rules-invvol`, the window counts match dates, so a sleeve that bets in bursts has its risk under-estimated between the bursts.
- **Levered sleeves.** Each sleeve stakes about 1% a bet, so the mean exposure is 0.07%, and the position check fails whatever the edge.

## Literature issues opened

None. Kaunitz, Zhong and Kreiner (2017) are reviewed in `docs/literature/beating-the-bookies.md`, and Maillard, Roncalli and Teïletche (2010) in `docs/literature/equal-risk-contribution.md`. Elaad, Kantor and Krumer (2018) have the open issue #1499.
