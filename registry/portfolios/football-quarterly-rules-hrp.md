# Three quarterly football betting rules under hierarchical risk parity

Draw `draw-1211142010`: a revise draw for a quarterly portfolio in the sports betting market. It names `football-three-rules-hrp`. This unit is a new trial in that unit's family, and that unit's result stays published. This thesis was written before any test.

## In brief

- **Claim:** Three quarterly football betting rules that bet on different matches give a higher Sharpe ratio over cash than the best member alone.
- **Rule:** Hold `football-promoted-away-start`, `football-flb-calibration-margin-free` and `football-leader-back-run-in`, weighted by hierarchical risk parity over 500 dates, with quarterly rebalancing.
- **Result:** Sharpe +0.16 and +2.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 15%; rejected.

## The claim

Three football betting rules that act each quarter, and bet on different matches, give a portfolio whose Sharpe ratio over cash is higher than the best of its members' alone, when hierarchical risk parity sets the weights once each quarter.

## What failed in `football-three-rules-hrp`

That portfolio held `football-promoted-away-start`, `football-odds-dispersion` and `football-relegation-sensitive-games` under HRP, with weekly rebalancing. Its Sharpe ratio over cash was −0.08 after the rerun of 2026-12-06, and its verdict was rejected. Its write-up gives three reasons:

1. **HRP put the bankroll on the sleeve with the least variance, and that sleeve lost.** `football-relegation-sensitive-games` bets about four times a season, so its variance was the smallest, and HRP gave it 91% to 99% of the bankroll in most years. It lost 6.0% per unit staked.
2. **Every sleeve held almost nothing.** The mean gross exposure was 0.03%, so the position check failed and the bill rate was almost all of the return.
3. **The horizons did not match.** Its members act daily, weekly and quarterly, so the portfolio rebalanced at the finest horizon, each week, and a weekly window of 500 dates mixed a daily sleeve with two sleeves that bet a few days each season.

## The revision

This unit keeps the three ideas and the weighting, and changes the members so that each one acts each quarter and bets more often:

- **Promoted teams away early in the season:** `football-promoted-away-start`, the same member (D1 and I1, quarterly). It is the one member of the old portfolio that acts each quarter.
- **A price above a fair probability:** `football-flb-calibration-margin-free` replaces `football-odds-dispersion`. The old member bet when the best price beat the bookmakers' consensus. The new one bets when the best price beats a fair probability from a favourite–longshot curve fitted, with the margin removed, on earlier matches only (I1, SP1 and G1, quarterly). Both bet that one price is too long. The new one bet 4,838 times from 2003, against 598 for the old one, and its mean gross exposure was 1.5%. It is the member of the `football-flb-calibration` family that removes the margin, which is the nearest to the old member's consensus price. It is also the broadest of that family that bets.
- **Incentives in the last weeks of a season:** `football-leader-back-run-in` replaces `football-relegation-sensitive-games`. The old member bet on the team fighting relegation on the last day. The new one backs the league leader in the run-in (F2, D2, E1, E2 and E3, quarterly). Both bet that a team with more at stake at the end of a season is priced too low. The new one bet 1,220 times, against 106 for the old one.

So the three sleeves bet in eight divisions with no division in common between the second and third, and at different times of the season: the first nine rounds, all the season, and the run-in.

The members were chosen with their own results known. Each one's verdict is rejected, and the choice of the replacement within each idea is a selection that the deflated Sharpe ratio here does not count (*What it did without*, below).

## The mechanism

Bets on different matches are close to independent, so the sleeves' excess returns are close to uncorrelated, and a mix of them has less variance than each one. HRP gives each sleeve a weight in inverse proportion to its variance, inside the clusters of its correlation tree.

The revision addresses the first failure through the members, not the weighting. All three sleeves now bet hundreds or thousands of times, so no sleeve has a small variance only because it seldom bets. The weight then follows how much each bet risks, not how seldom a sleeve bets. The quarterly rebalance matches every member's horizon, so the window of 500 dates holds two to three seasons of each sleeve.

Who loses: the bookmakers whose prices the rules beat, if they beat any. This portfolio adds no edge. It can only spread the risk of the edges that its members have.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: "Building Diversified Portfolios that Outperform Out-of-Sample", *The Journal of Portfolio Management* 42(4). Its tests are on simulated returns, so it states no sample end. It was published in 2016. With no sample end stated, none is given here, and the spec has no `source`.
- Hubáček, Šourek and Železný (2019), reviewed in `docs/literature/decorrelated-sports-betting.md`: a bettor profits where its forecast differs from the bookmaker's and is right, and they size each round of bets as a portfolio.
- The members' own recorded runs, each rejected alone. Each one's Sharpe ratio over its benchmark a period, from `backtests/<id>.json`: `football-promoted-away-start` −0.004 (608 bets, mean gross exposure 0.19%), `football-flb-calibration-margin-free` +0.013 (4,838 bets, 1.52%) and `football-leader-back-run-in` +0.007 (1,220 bets, 0.23%).

## What the dependency graph says

Nothing. The members bet on football divisions, which have match rows and no daily bars. The graph reads daily bars, so it has no edge into any of the eight divisions (`docs/tickers/SP1.md` and `docs/tickers/D1.md`, section 4, give counts from the match rows only). The thesis uses no edge.

## The exact rule

- Strategies: `football-promoted-away-start`, `football-flb-calibration-margin-free` and `football-leader-back-run-in`, each run with its own parameters, on its own leagues, by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve.
- The calendar is every date on which a member has a return. On a date when a member doesn't bet, its sleeve earns the bill rate.
- Weighting: `hrp`, with `window: 500`, on each sleeve's last 500 returns less the bill rate, from dates before the rebalance only. Until 500 dates have passed, the weights are equal. A sleeve with no bet in the window has weight 0.
- Rebalance: at the first date of each quarter, the horizon of all three members. Between rebalances, the sleeves drift. Moving money between sleeves costs nothing, because it is cash.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash above the best member's on the portfolio's calendar, and a deflated Sharpe ratio below the harness's level, because each member's edge is small. The mean gross exposure is expected to stay under 1%, so the position check is expected to fail again: HRP will put more of the bankroll on the two sleeves with small stakes.

Refuted if the portfolio's Sharpe ratio over cash is at or below its best member's Sharpe ratio over cash on the same dates. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.

## The result

The test: `scripts/backtest_portfolios.py --betting football-quarterly-rules-hrp`, one run, through the betting-portfolio harness. Each member was replayed alone on its own leagues' matches from football-data, with idle cash at the three-month bill rate. The calendar is 5,778 match dates from 2000-08-11 to 2026-05-24, about 25.8 years. The three sleeves placed 6,666 bets: 4,838 for `football-flb-calibration-margin-free`, 1,220 for `football-leader-back-run-in` and 608 for `football-promoted-away-start`, the same counts as their own records.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.791 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha. The mean excess over cash after costs and tax is +0.000036 a period, above 0. The position check failed again: the mean gross exposure is 0.27%, under the least of 1%. That is nine times the old portfolio's 0.03%, but the returns are still mostly the bill rate.

| Metric | Portfolio | `football-flb-calibration-margin-free` | `football-leader-back-run-in` | `football-promoted-away-start` | Cash |
| --- | --- | --- | --- | --- | --- |
| Return in all | +91.9% | +107.0% | +83.9% | +20.0% | +60.9% |
| A year | +2.56% | | | | +1.86% |
| Volatility, a year | 5.2% | 10.8% | 7.6% | 11.4% | |
| Max drawdown | −14.8% | −34.5% | −19.8% | −31.5% | |
| Sharpe ratio over cash, a year | +0.157 (SE 0.20) | +0.144 | +0.106 | −0.044 | |
| Sharpe ratio over cash, to 2016 / after 2016 | +0.35 / −0.11 | +0.14 / +0.15 | +0.16 / +0.01 | +0.08 / −0.26 | |

Each member's column is its sleeve on the portfolio's calendar: cash on the dates when it has no return. The annual figures use 224 match dates a year. The correlations of the sleeves' excess returns are from −0.013 to 0.000. The mean weights were 40% for `football-flb-calibration-margin-free`, 40% for `football-leader-back-run-in` and 19% for `football-promoted-away-start`. The sleeves contributed +0.0000713, +0.0000286 and +0.0000188 a period of the mean return.

**The thesis held, but only by a margin far inside the noise.** It named a Sharpe ratio over cash at or below the best member's as a refutation. The portfolio's is +0.157 a year, and the best member's, `football-flb-calibration-margin-free`, is +0.144. The difference, 0.013, is a fifteenth of one standard error. The revision did change what failed before:

- **HRP no longer put the bankroll on one sleeve.** With all three sleeves betting hundreds of times or more, the mean weights were 40%, 40% and 19%, against 91% to 99% on one sleeve in the old portfolio. The portfolio's volatility, 5.2% a year, is under half of the steadiest member's (7.6%), and its drawdown, 14.8%, is under that member's 19.8%. So the diversification that the mechanism named was there.
- **The sleeves held more.** The exposure rose from 0.03% to 0.27%, because the new members bet more often. It is still under 1%, as the thesis expected, so the position check failed.

The split at 2016, López de Prado's publication year, is the weak part. To 2016, the portfolio's Sharpe ratio over cash was +0.35, above every member's. After 2016 it was −0.11, below `football-flb-calibration-margin-free`'s +0.15. HRP gave about 60% of the bankroll to the two sleeves whose edge went to about 0 or below after 2016, because their variance is small, not because they had an edge. So the first failure of the old portfolio, that HRP weighs by variance and not by edge, is still there in the second half. There was no `source` with a sample end, so there is no `after the source` check.

Each member's own checks against the closing prices failed: the log score, the Brier score and the closing line value. Each beat its price-matched random-bet null, with p = 0.001 and 0.008 for the two that earned money, and p = 0.13 for `football-promoted-away-start`. So what edge there is, is in the rules' choice of bets, not in better prices than the close.

## What it did without

- **Its family's trials.** Portfolios have no `family` field, so the deflated Sharpe ratio counts 1 trial. This portfolio is the fourth of the three-rules idea (`football-three-rules-equal`, `-invvol` and `-hrp` came before), and the choice of the new members with their own results known is a selection that it doesn't count. With those trials counted, the DSR would be lower than 0.791.
- **A weighting that reads edge.** HRP reads only variance and correlation. A rule that read each sleeve's mean would need many more bets than a few hundred to estimate it.
- **Bigger stakes.** Each member stakes about 1% of its sleeve a bet, so no mix of these sleeves reaches a mean exposure of 1%. A betting portfolio passes the position check only with members that bet more, or with larger stakes.

## Literature issues opened

None. López de Prado (2016) is reviewed in `docs/literature/hierarchical-risk-parity.md`, and Hubáček, Šourek and Železný (2019) in `docs/literature/decorrelated-sports-betting.md`.
