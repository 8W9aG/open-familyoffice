# Three margin-free favourite–longshot rules on separate leagues, with equal weights

Draw `draw-1211180657`: a revise draw for `football-three-rules-equal`, a portfolio in the sports betting market, at the quarterly horizon. This thesis was written before any test.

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
