# The weekly football betting rules under shrunk minimum-variance weights

Draw `draw-1203054525`: an explore draw for a weekly portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `eth-btc-ratio-hourly` and `football-ghost-games-away`, with `shrunk_min_variance` weighting. The betting-portfolio harness can't hold a betting strategy beside a price strategy (`open_familyoffice/betting/betting_portfolios.py`), so `eth-btc-ratio-hourly` can't be a member. `football-ghost-games-away` acts daily, so it is left out for the draw's weekly horizon. Its bets also fall only from May 2020 to June 2021, so its sleeve is cash on almost every date. The weighting is the draw's own.

## In brief

- **Claim:** Shrunk minimum-variance weights give the weekly football betting rules a higher Sharpe ratio over cash than each rule alone.
- **Rule:** Hold `football-midweek-away`, `football-relegation-sensitive-games` and `football-relegation-sensitive-games-second-divisions`, with shrunk minimum-variance weights over 500 dates, rebalanced weekly.
- **Result:** Sharpe -0.54 and -0.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 37%; rejected.

## The members

The rule that chooses the members does not read their results: every football rule with a betting replay whose horizon is weekly. They are:

- `football-midweek-away`: the away team in league matches from Tuesday to Thursday, E0 to E3 (Krumer and Lechner, 2018).
- `football-relegation-sensitive-games`: the team fighting relegation on the last day, against an opponent with nothing at stake, SP1, I1, E1 and E2 (Elaad, Kantor and Krumer, 2018).
- `football-relegation-sensitive-games-second-divisions`: the same rule on SP2 and I2.

The last two are trials of one family, but they bet on different divisions, so they never bet on the same match. All three members are weekly, so the portfolio rebalances at the first match date of each ISO week.

## The claim

With long-only minimum-variance weights on the Ledoit–Wolf shrunk covariance matrix, the weekly football rules give a portfolio whose Sharpe ratio over cash is higher than each member's sleeve alone on the same calendar.

## The mechanism

Bets on different matches in different divisions are close to uncorrelated. Minimum variance then puts more weight on the sleeves with less variance, and the shrinkage towards constant correlation keeps the estimate stable when the sleeves bet on few dates. If the sleeves' Sharpe ratios are about equal, the minimum-variance portfolio has the highest Sharpe ratio of all mixes, and it is above each member's.

Who loses: the bookmakers whose prices the rules beat, if they beat any. The portfolio adds no edge of its own.

## The sources

- Ledoit and Wolf (2004), "Honey, I shrunk the sample covariance matrix", reviewed in `docs/literature/honey-shrunk-covariance.md`: the constant-correlation shrinkage target.
- Jagannathan and Ma (2003), reviewed in `docs/literature/jagannathan-ma-constraints.md`: the long-only constraint acts as a shrinkage of the covariance matrix.
- The members' sources: Krumer and Lechner (2018) and Elaad, Kantor and Krumer (2018), as each member's spec gives them.

The weighting's sources test no football data, so they have no sample end here. The spec has no `source`, and there is no `after the source` split.

## The exact rule

- Strategies: `football-midweek-away`, `football-relegation-sensitive-games` and `football-relegation-sensitive-games-second-divisions`, each run with its own parameters on its own divisions by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On other dates a sleeve earns the bill rate, as the betting-portfolio harness does.
- Weighting: `shrunk_min_variance`, with `window: 500`, on each sleeve's last 500 returns less the bill rate, from dates before the rebalance only. 500 dates are about two seasons, so each window holds two last days of a season. Until 500 dates have passed, the weights are equal. A sleeve with no bet in the window has weight 0.
- Rebalance: at the first date of each ISO week. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the claim does not hold, and the weights collapse. The two relegation sleeves bet on a few dates each season only (106 and 40 bets in 26 seasons), so their excess returns are 0 on almost every date of the window, and their variance is far below the midweek sleeve's (11,120 bets). Minimum variance will put almost all of the bankroll on them. I expect a mean weight above 90% on the two relegation sleeves together, a mean gross exposure far below 1%, so the position check fails, and a Sharpe ratio over cash close to that of the relegation sleeves' mix. The minimum-variance optimum reads variance, not the frequency of bets, so it treats a sleeve that rarely bets as a safe asset.

Refuted if the portfolio's Sharpe ratio over cash is at or below the best member's sleeve Sharpe ratio over cash on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.

## The result

The test: `scripts/backtest_portfolios.py --betting football-weekly-rules-minvar`, one run, through the betting-portfolio harness. Each member was replayed alone on its own divisions' matches from football-data, with idle cash at the three-month bill rate. The calendar is 5,908 match dates from 2000-08-12 to 2026-05-31, about 25.8 years, with 11,266 bets in all.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.386 against the level 0.95, over 1 trial. The mean excess over cash is −0.000090 a period, and StepM doesn't reject a zero alpha. The position check failed: the mean gross exposure is 0.07%, under the least of 1%.

| Metric | Portfolio | `football-midweek-away` | `football-relegation-sensitive-games` | `football-relegation-sensitive-games-second-divisions` | Cash |
| --- | --- | --- | --- | --- | --- |
| Return in all | −7.2% | −99.8% | +50.1% | +67.0% | +61.1% |
| Volatility, a year | 3.8% | 34.3% | 2.2% | 1.3% | 0.4% |
| Max drawdown | −37.4% | −99.8% | −5.5% | −2.9% | |
| Sharpe ratio over cash, a year | −0.54 | −0.59 | −0.12 | +0.11 | |
| Sharpe ratio over cash, to 2018 / after 2018 | −0.64 / −0.23 | −0.58 / −0.60 | −0.06 / −0.23 | +0.17 / −0.00 | |
| Mean weight | | 2.9% | 37.9% | 59.2% | |
| Share of the portfolio's risk | | 85.8% | 7.8% | 6.4% | |

Each member's column is its sleeve on the portfolio's calendar. The Sharpe ratios are annualised with the calendar's 229 match dates a year. The excess returns of the three sleeves are close to uncorrelated, with correlations from −0.008 to 0.003.

**The thesis did not hold, as the thesis expected.** It named a Sharpe ratio over cash at or below the best member's as a refutation. The portfolio's is −0.54 a year. The best member's sleeve is `football-relegation-sensitive-games-second-divisions`'s, at +0.11.

**The weights collapsed, as expected.** The two relegation sleeves had a mean weight of 97.1% together, above the 90% that the thesis expected. They bet on a few dates each season, so their excess returns are 0 on almost every date of the window, and minimum variance treats them as close to cash. So the bankroll held almost nothing: the mean gross exposure was 0.07%.

**The equal-weight warm-up gave all of the loss.** Until 500 dates had passed, on 2002-10-13, the weights were equal, so `football-midweek-away` had a third of the bankroll. That sleeve lost 99.8% in all. The portfolio's whole max drawdown, −37.4%, fell from 2000-10-16 to 2002-09-10, in the warm-up. The warm-up also gives most of the midweek sleeve's 85.8% share of the risk. After the warm-up, the portfolio returned +38.3% with a volatility of 1.5% a year and a Sharpe ratio over cash of −0.22, so it stayed below cash.

A weighting can't make an edge that no member has. Minimum variance moved the bankroll away from the sleeve that lost most, but it moved it to sleeves that are almost all cash. Only `football-relegation-sensitive-games-second-divisions` has a Sharpe ratio over cash above 0, and it is 0.00 after 2018.

The spec has no `source`, so there is no `after the source` check. The split at 2018, the year in which both member sources were published, is in the table. After 2018, no sleeve has a Sharpe ratio over cash above 0.

## What it did without

- **Price strategies.** The draw suggested `eth-btc-ratio-hourly`. The harness can't yet hold a betting strategy beside a price strategy.
- **A rule for sparse sleeves.** The minimum-variance rule reads variance, not how often a sleeve bets. A sleeve that bets twice a season looks like cash. A weighting on the variance of the dates on which a sleeve bets, or on its volatility per bet, would not mistake it for cash.
- **A warm-up without bets.** The weights are equal until the window fills, so the first two seasons hold a third of the bankroll in the sleeve that lost most. A warm-up in cash would remove that loss, but it would change the harness for every portfolio.
- **Levered sleeves.** Each rule stakes about 1% of its sleeve a bet, so the exposure is far under the position check's least of 1% (#1535).
- **Its family's trials.** A portfolio spec has no `family` field, so the deflated Sharpe ratio counts 1 trial (#1554).

## Literature issues opened

None. Ledoit and Wolf (2004) is reviewed in `docs/literature/honey-shrunk-covariance.md`, and Jagannathan and Ma (2003) in `docs/literature/jagannathan-ma-constraints.md`. Krumer and Lechner (2018) is #1475, and Elaad, Kantor and Krumer (2018) is #1499.
