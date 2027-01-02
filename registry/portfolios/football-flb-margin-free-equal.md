# Three margin-free favourite–longshot rules on separate leagues, with equal weights

Draw `draw-1211180657`: a revise draw for `football-three-rules-equal`, a portfolio in the sports betting market, at the quarterly horizon. This thesis was written before any test.

## In brief

- **Claim:** Three margin-free favourite–longshot rules on separate leagues, with equal weights, give a Sharpe ratio over cash above 0 and above each member's.
- **Rule:** Hold `football-flb-calibration-margin-free`, `football-flb-calibration-margin-free-england` and `football-flb-calibration-portugal` at a third of the bankroll each, with quarterly rebalancing.
- **Result:** Sharpe +0.52 and +4.1% a year, against bills' +1.7% a year, from 2002 to 2026, with a drawdown of 8%; candidate.

## What failed, and what this revision changes

`football-three-rules-equal` was rejected, and its thesis did not hold. After #1443, its Sharpe ratio over cash is −0.08 a year. Its family has three weightings of the same three members (HRP, 1/N and inverse volatility), and each one is below cash. The write-ups found three causes:

1. **The members have no edge.** After #1443, each of the three sleeves is below cash. No weighting of them can beat cash.
2. **The sleeves bet in bursts,** a few weeks each season, so a window of match dates gives a poor estimate of their risk.
3. **Equal capital is not equal risk.** One sleeve, `football-promoted-away-start`, with a volatility of 11.4% a year, had 94.5% of the risk under 1/N.

`football-price-beats-reference-equal` changed the members to two daily rules that bet only when the best price beats a reference price, and its thesis held (Sharpe ratio over cash +0.55). That revision is daily. This draw is quarterly, so a portfolio of this draw can hold only quarterly rules (`schedule.finest`).

This revision keeps equal weights and changes the members to the quarterly rules with the same mechanism: the best price beats a reference price. In the favourite–longshot calibration family (`football-flb-calibration`), the reference is a curve fitted on every earlier match of a league: the frequency of a result against its margin-free implied probability (Angelini and De Angelis, 2019). The members are chosen by a rule, not by their records:

- **Every member of the family that removes the margin and bets at the best price,** because removing the margin was the family's fix for a curve whose intercept moved as the files added bookmakers.
- **One member for each set of leagues,** so that no two sleeves bet on the same match.

Three members meet the rule:

| Member | Leagues |
| --- | --- |
| `football-flb-calibration-margin-free` | I1, SP1, G1 |
| `football-flb-calibration-margin-free-england` | E0, E1, E2, E3 |
| `football-flb-calibration-portugal` | P1 |

`football-flb-calibration-pinnacle-england` also removes a margin, but it bets at Pinnacle's price, not at the best price, and on the same English matches as `football-flb-calibration-margin-free-england`. So it is left out.

These members bet on many matches in each season, so they bet in bursts less than the old members (cause 2). Their volatilities differ by a factor of about two, not six, so 1/N gives the risk less unevenly (cause 3). Cause 1 is the one that this revision tests.

## The claim

With equal weights, three margin-free favourite–longshot rules on separate leagues give a Sharpe ratio over cash above 0, and above that of each member alone.

## The mechanism

Bettors overpay for longshots and underpay for favourites, and bookmakers set prices to take that money, so the favourite–longshot bias stays in the prices (Angelini and De Angelis, 2019). A curve fitted on past matches estimates the true probability at each price. Where the best price on offer is longer than the curve's lower band says it should be, the bet has a positive expected value. The losers are the bookmakers whose stale or generous prices the best price takes, and the bettors whose bets on longshots pay the margin.

The three sleeves bet on different leagues, so their results are close to independent. With close to independent sleeves that each earn above cash, the mean of the sleeves keeps the edge and cuts the variance, so the Sharpe ratio of the mix is higher than each sleeve's. 1/N reads no variance and no mean, so it can't make the estimation errors that HRP made in this family (DeMiguel, Garlappi and Uppal, 2009).

## The sources

- Angelini and De Angelis (2019), "Efficiency of online football betting markets", reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017; the members' specs give its sample end as 2017 and its publication as 2019. The members' own records split at 2017. A portfolio spec has no `source`, so the portfolio's record has no `after the source` check.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N beats optimised weights out of sample when the estimation error is large.
- The family's earlier trials: `football-three-rules-hrp`, `football-three-rules-equal`, `football-three-rules-invvol` and `football-price-beats-reference-equal`.

## What the dependency graph says

Nothing. The members bet on football divisions, which have match rows and no daily bars. The graph reads daily bars, so it has no edge into any of the eight divisions (`docs/tickers/SP1.md`, section 4, gives counts from the match rows only). The thesis uses no edge.

## The exact rule

- Strategies: `football-flb-calibration-margin-free`, `football-flb-calibration-margin-free-england` and `football-flb-calibration-portugal`, each with its own parameters, on its own leagues, by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes (1% a bet), as shares of the sleeve.
- The calendar is every date on which a member has a return. On a date when a member doesn't bet, its sleeve earns the bill rate.
- Weighting: `equal`, a third to each sleeve, with no window.
- Rebalance: each quarter, because each member is quarterly. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash above 0 a year, and above each member's alone on the portfolio's calendar. The position check will likely fail: the members' mean gross exposures are 1.52%, 0.32% and 0.56%, so a third of each is under 1%.

Refuted if the Sharpe ratio over cash is at or below 0 a year, or at or below the best member's on the same calendar. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.

A caution, written before the test: I read the members' records before I chose the rule for members. Each member's Sharpe ratio was positive, so a positive result here carries that hindsight.

## The result

The test: `scripts/backtest_portfolios.py --betting football-flb-margin-free-equal`, one run, through the betting-portfolio harness, on the persistent store `~/.cache/open-familyoffice/backtests/portfolios`. The store had the football-data matches staged on 8 December 2026 (11 December for P1) and FRED's DTB3. The calendar has 5,226 match dates from 2002-03-12 to 2026-05-24, about 24.2 years, with 7,806 bets: 4,838 from `football-flb-calibration-margin-free`, 1,438 from `football-flb-calibration-margin-free-england` and 1,530 from `football-flb-calibration-portugal`. Idle cash earns the three-month bill rate.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.996 against the level 0.95, over 1 trial. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess over cash after tax is +0.000114 a period. The position check failed: the mean gross exposure is 0.50%, under the least of 1%. That check alone stops a candidate.

| Metric | This portfolio | Cash |
| --- | --- | --- |
| Return in all | +167% | +51.2% |
| A year | +4.15% | +1.72% |
| Volatility | 4.63% | |
| Max drawdown | −8.0% | |
| Sharpe ratio over cash, a year | +0.53 | |
| Sharpe ratio over cash, to 2016 / after 2016 | +0.32 / +0.76 | |
| Sharpe ratio over cash, to Feb 2017 / after | +0.45 / +0.65 | |
| Bets | 7,806 | |

The members' sleeves, on the portfolio's calendar:

| Sleeve | Sharpe ratio over cash, a year | Volatility, a year | ROI a bet | Share of the risk | To Feb 2017 / after |
| --- | --- | --- | --- | --- | --- |
| `football-flb-calibration-margin-free` | +0.15 | 11.1% | +0.8% | 64.9% | +0.19 / +0.09 |
| `football-flb-calibration-margin-free-england` | +0.26 | 6.1% | +2.7% | 19.8% | +0.30 / +0.20 |
| `football-flb-calibration-portugal` | +0.77 | 5.3% | +6.4% | 15.4% | +0.48 / +1.09 |

The sleeves' excess returns are close to uncorrelated, with correlations from +0.002 to +0.022. Each sleeve beats a random bettor at the same prices (p from 0.001 to 0.003) and beats always backing the favourite. Only the English sleeve beats the closing line: a mean closing line value of +1.49%, with 62.4% of its bets above the closing price. The Italian, Spanish and Greek sleeve has −0.05%, and the Portuguese sleeve −0.68%. Each sleeve fails the log-score and Brier-score checks against the closing prices: the fitted curve is a worse forecast than the closing price, though the bets it picks earn more than cash.

**The thesis did not hold.** It named two conditions. The first held: the Sharpe ratio over cash is +0.53 a year, above 0, and well above the −0.08 of `football-three-rules-equal` after #1443. The change of members addressed the first cause in the family: these members have an edge over cash, and the old ones had none. The second condition failed: +0.53 is below the Portuguese sleeve's +0.77 on the same calendar. The thesis named that as a refutation.

The cause is the third cause from the family again: equal capital is not equal risk. The thesis said that the members' volatilities differ by a factor of about two, so 1/N would give the risk less unevenly. It did, but not enough: `football-flb-calibration-margin-free`, with the largest volatility and the smallest Sharpe ratio, has 64.9% of the risk. So the mix is close to that sleeve plus some diversification. With three close to uncorrelated sleeves, the mix beats its best member only when the members' Sharpe ratios are close. Here the best member's is about five times the worst's, so even close to independent sleeves can't lift the mix above it.

The edge held after Angelini and De Angelis's sample end: the portfolio's Sharpe ratio over cash is +0.45 to February 2017 and +0.65 after it. The Portuguese sleeve's rose after it. The other two fell, but stayed above 0. A portfolio spec has no `source`, so the record has no `after the source` check of its own.

Two cautions make the result weaker than its deflated Sharpe ratio says:

- **Hindsight in the choice of members.** I read the members' records before I wrote the rule that chose them, and each member's Sharpe ratio was positive. The members are 3 of the 8 trials of `football-flb-calibration`, whose own deflated Sharpe ratios are 0.143, 0.134 and 0.977 over 8 trials. This portfolio's deflated Sharpe ratio counts 1 trial, because a portfolio has no `family` (#1554). Over the 6 trials of its own family, this one included (`football-three-rules-hrp`, `-equal`, `-invvol`, `football-price-beats-reference-equal` and `football-quarterly-rules-hrp`), and the members' trials, it would be lower.
- **Prices that can't be filled.** Two sleeves don't beat the closing line on average. Their edge comes from the best price across many bookmakers, which can be a stale quote, and bookmakers limit accounts that win. The backtest assumes that each best price takes the stake.

## What it did without

- **Its family's trials.** A portfolio spec has no `family` field, so the deflated Sharpe ratio counts 1 trial, and not the five earlier portfolios of the family. #1554 asks for portfolio families.
- **Levered sleeves.** Each bet stakes 1% of a sleeve, so the mean exposure is 0.50%, under the position check's 1%.
- **Executable prices.** The members' `wanted` entries ask for Betfair Exchange's executable odds and depth, to test whether the best prices could be filled.

## Literature issues opened

None. Angelini and De Angelis (2019) are reviewed in `docs/literature/football-betting-efficiency.md`, and DeMiguel, Garlappi and Uppal (2009) in `docs/literature/optimal-versus-naive-diversification.md`.

## Note, 2026-12-15: protocol version 12

From 2026-12-15 (#3123), the verdict's position check judges a discrete event run on its bets or filled orders, not on its mean gross exposure. One bet or filled order passes it. The DSR, StepM and the excess check still read the run's excess over the bills. A portfolio of only betting or contract sleeves is judged the same way. On the rerun, the portfolio placed 7,806 bets, with a mean gross exposure of 0.50%. Its returns are the same as before. The position check was its only failed check, so the verdict moves from "rejected" to "paper trade". #3172 is its paper.

**Note, 2026-12-31 (#5044): the verdict is now "candidate".** The members were chosen with their records known. The spec now says so with `chosen_by_results: 2026-12-11`. The verdict can't be above candidate until returns after that day pass the checks on their own. No other check changed, and the returns are the same.
