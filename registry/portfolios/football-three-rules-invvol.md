# Three football betting rules with inverse-volatility weights

Draw `draw-1204151525`: a revise draw for `football-three-rules-equal`, a daily-horizon draw in the sports betting market. This thesis was written before any test.

`football-three-rules-equal` was rejected, and its thesis did not hold. Its Sharpe ratio over cash was +0.02 a year, below the +0.13 of `football-three-rules-hrp`, the unit that it revised. Its write-up gives the cause: equal capital is not equal risk. The sleeve of `football-promoted-away-start` has a volatility of 11.4% a year, and the other two sleeves have 1.7% and 2.2%. So, with a third of the bankroll on each sleeve, that one sleeve gave 94.5% of the portfolio's variance. The portfolio was close to that one sleeve, which has a Sharpe ratio over cash of +0.01.

This revision changes one thing again: the weighting. It keeps the same three members, with their own parameters, and weighs each sleeve in inverse proportion to its volatility over its last 500 match dates. So each sleeve has about the same share of the risk. It is the third weighting of these three members: HRP, 1/N, and now inverse volatility.

## In brief

- **Claim:** Inverse-volatility weights give three football betting rules a higher Sharpe ratio over cash than equal weights gave the same rules.
- **Rule:** Hold `football-promoted-away-start`, `football-odds-dispersion` and `football-relegation-sensitive-games`, weighted in inverse proportion to their volatility over 500 dates, with weekly rebalancing.
- **Result:** Sharpe -0.07 and +1.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 9%; rejected.

## The claim

With inverse-volatility weights, the three football rules of `football-three-rules-equal` give a higher Sharpe ratio over cash than the same three rules with equal weights.

## The mechanism

The three sleeves' excess returns are close to uncorrelated: from −0.02 to +0.002 in the earlier runs. Maillard, Roncalli and Teïletche (2010) show that, when the correlations are equal, the equal risk contribution (ERC) portfolio is the inverse-volatility portfolio. So here inverse volatility gives each sleeve close to a third of the risk.

With equal risk on uncorrelated sleeves, the portfolio's Sharpe ratio is close to the sum of the sleeves' Sharpe ratios over √3. With the earlier run's sleeve Sharpe ratios, +0.25, +0.01 and −0.11, that is about +0.09. Under 1/N, the portfolio's Sharpe ratio was close to the one sleeve that held the risk, +0.01. So the gain comes from giving `football-odds-dispersion`, the sleeve with the largest Sharpe ratio, a third of the risk and not about 2%.

Inverse volatility differs from HRP. With three close to uncorrelated sleeves, HRP is close to inverse variance, 1/σ², which pushes the weights further to the sleeve with the least variance. Inverse volatility, 1/σ, is between 1/N and inverse variance.

Two limits on the gain:

- `football-odds-dispersion` bets only from the 2019/20 season. Before then its sleeve is cash, its excess returns don't vary, and it gets weight 0. Then the two other sleeves share the bankroll, about 16% and 84%, and most of the bankroll goes to `football-relegation-sensitive-games`, which has a negative Sharpe ratio. That is the same as HRP before 2019.
- A window of 500 match dates is about 2.5 years. A sleeve that bets a few times a season has few bets in its window, so its volatility estimate is noisy.

Who loses: the bookmakers whose prices the rules beat, if they beat any. The portfolio adds no edge. It only changes how the members' edges are spread.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: "The Properties of Equally Weighted Risk Contribution Portfolios", *The Journal of Portfolio Management* 36(4). The review read the May 2009 working paper. Its tests are on industry sectors, commodities and asset classes, not on bets. The spec has no `source`, because a split at a date from those data says nothing about this rule's edge.
- `football-three-rules-equal`'s run: the sleeves' volatilities, 11.4%, 1.7% and 2.2% a year, and their Sharpe ratios over cash, +0.01 (`football-promoted-away-start`), +0.25 (`football-odds-dispersion`) and −0.11 (`football-relegation-sensitive-games`), from 2000-08-11 to 2026-05-24.
- `football-three-rules-hrp`'s run: the HRP weights, 91% to 99% on `football-relegation-sensitive-games` until 2019.

## The exact rule

- Strategies: `football-promoted-away-start`, `football-odds-dispersion` and `football-relegation-sensitive-games`, each run with its own parameters, on its own leagues, by the betting replay. These are the same members as in `football-three-rules-equal` and `football-three-rules-hrp`.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On a date when a member doesn't bet, its sleeve earns the bill rate.
- Weighting: `inverse_volatility` with `window: 500`. Each sleeve's weight is 1/σ of its last 500 returns less the bill rate, scaled so the weights sum to 1. A sleeve whose last 500 excess returns don't vary gets 0. Before 500 dates are known, the weights are equal.
- Rebalance: at the first date of each ISO week, as for the earlier two units. Between rebalances, the sleeves drift. Moving money between sleeves costs nothing, because it is cash.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash above +0.02 a year, the equal-weight portfolio's, near +0.09, and below +0.25, the best member's. It may be above or below HRP's +0.13. The position check will fail again, because the mean exposure stays near 0, so the unit will not be a candidate.

Refuted if the Sharpe ratio over cash is at or below +0.02 a year on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.

## The result

The test: `scripts/backtest_portfolios.py --betting football-three-rules-invvol`, one run, through the betting-portfolio harness. It used the same football-data matches and the same calendar as `football-three-rules-equal` and `football-three-rules-hrp`: 5,107 match dates from 2000-08-11 to 2026-05-24, about 25.8 years, with 721 bets in all. Idle cash earns the three-month bill rate.

The records of the two earlier units in `backtests/portfolios/` come from a second run on 2026-12-03, and they count 749 bets. With this branch's code and the 721-bet matches, the two earlier units give the figures of their write-ups again: +0.02 for equal weights and +0.13 for HRP. So the table compares the three weightings on the same bets.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.731 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha. The mean excess over cash is +0.000016 a period. The position check failed: the mean gross exposure is 0.03%, under the least of 1%, so the returns are mostly the bill rate.

| Metric | Inverse volatility | Equal weights | HRP | Cash |
| --- | --- | --- | --- | --- |
| Return in all | +73.2% | +61.2% | +73.1% | +60.8% |
| A year | +2.15% | +1.87% | +2.15% | +1.86% |
| Volatility | 2.77% | 3.90% | 2.38% | |
| Max drawdown | −4.5% | −7.9% | −4.8% | |
| Sharpe ratio over cash, a year | +0.12 | +0.02 | +0.13 | |
| Mean weight: `football-odds-dispersion` | 17.7% | 33.3% | 19.9% | |
| Mean weight: `football-promoted-away-start` | 14.8% | 33.3% | 5.9% | |
| Mean weight: `football-relegation-sensitive-games` | 67.5% | 33.3% | 74.2% | |

**The thesis held.** The Sharpe ratio over cash is +0.12 a year, above equal weights' +0.02, and near the +0.09 expected. It is not above HRP's +0.13. The gap between +0.12 and +0.13 is far smaller than the error of a Sharpe ratio over 26 years. So inverse volatility and HRP did about as well here.

The risk did not split in thirds. The record's risk contributions are 59% for `football-promoted-away-start`, 34% for `football-relegation-sensitive-games` and 6.5% for `football-odds-dispersion`. Under equal weights, the first had 94.5%. So inverse volatility moved the risk away from the sleeve with no edge, as the thesis said, but only in part. Two causes:

- **`football-odds-dispersion` is cash until 2019.** For 19 of the 26 years, only two sleeves have weights, and the sleeve with the edge has no risk at all.
- **The bets come in bursts.** `football-promoted-away-start` bets only in the first nine matches of a season. A window of 500 match dates spans about 2.5 seasons. So its volatility in the window is the mean of a few busy weeks and many idle weeks. The risk in a busy week is larger than that mean.

The Sharpe ratio over cash is +0.13 to 2016 and +0.11 after it. From the 2019/20 season, when `football-odds-dispersion` starts to bet, it is +0.04. That sleeve has 35 bets, and its own write-up says that 14 of them fell in nine days of April 2026. With so few bets, its volatility over 500 dates is small, so inverse volatility gives it a large weight, but it adds little return.

There was no `source` with a sample end, so there is no `after the source` check. Maillard, Roncalli and Teïletche (2010) find that ERC lies between minimum variance and 1/N. Here, inverse volatility lies between HRP, which is close to inverse variance, and 1/N in its weights, and its Sharpe ratio is close to HRP's.

Three weightings of these three rules have now been tried: HRP (+0.13), 1/N (+0.02) and inverse volatility (+0.12). None makes a candidate, because no weighting can add an edge that the members don't have, and the members stake almost nothing.

## What it did without

- **Its family's trials.** A portfolio spec has no `family` field, so the deflated Sharpe ratio counts 1 trial. It does not count the HRP and 1/N trials of the same three members. #1554 asks for portfolio families. With three trials, the deflated Sharpe ratio would be lower.
- **Levered sleeves.** Each sleeve stakes about 1% a bet, so the mean exposure is 0.03%. A portfolio spec can't lever a sleeve. #1535 asks to judge low-exposure units against the same time in the market.
- **Earlier best prices.** `football-odds-dispersion` reads the `Avg` and `Max` columns only from 2019/20, so that sleeve was cash for 19 of the 26 years. #1443 asks to read `BbAv` and `BbMx`.
- **A risk estimate from bets, not dates.** The window counts match dates, so a sleeve that bets in bursts has its risk under-estimated between the bursts. No weighting in the harness reads a sleeve's volatility per bet.

## Literature issues opened

None. Maillard, Roncalli and Teïletche (2010) are reviewed in `docs/literature/equal-risk-contribution.md`.

**2026-12-06 (#1443):** Rerun after `BbAv`/`BbMx` (2005/06–2018/19) gave `football-odds-dispersion` 598 bets from 2005 onward. Across 5,322 match dates (`2000-08-11` to `2026-05-24`) and 1,312 bets in all, return falls to +51.9% (+1.63%/yr vs cash +60.8% / +1.86%/yr), volatility 2.60%, max drawdown −8.6%, Sharpe −0.07, DSR 0.356, mean excess −0.000009/period, mean exposure 0.04%. Verdict remains `rejected`.
