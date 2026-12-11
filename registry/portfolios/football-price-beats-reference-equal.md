# Two football rules that bet when a price beats a reference price, with equal weights

Draw `draw-1211093412`: a revise draw for `football-three-rules-equal`, a portfolio in the sports betting market. This thesis was written before any test.

## What failed, and what this revision changes

`football-three-rules-equal` was rejected, and its thesis did not hold. Its family has three trials of the same three members: HRP, 1/N and inverse volatility. After #1443 gave `football-odds-dispersion` its bets from 2005, the 1/N record has a Sharpe ratio over cash of −0.08 a year. Each of the three sleeves is now below cash on that calendar:

| Sleeve | Sharpe ratio over cash, a year | Volatility, a year |
| --- | --- | --- |
| `football-odds-dispersion` | −0.06 | 6.6% |
| `football-promoted-away-start` | −0.04 | 11.4% |
| `football-relegation-sensitive-games` | −0.11 | 2.2% |

So no weighting of these three members can give a Sharpe ratio over cash above 0. The three write-ups found two more causes. The sleeves bet in bursts, a few weeks each season, so a window of match dates gives a poor estimate of their risk. And one sleeve, `football-promoted-away-start`, has almost all of the risk under 1/N.

This revision changes the members, and it keeps equal weights. It holds two rules that share one mechanism: each bets only when the best price on offer beats a reference price that is a better estimate of the true probability.

- `football-odds-dispersion-all-divisions`: the reference is the consensus of many bookmakers, less a margin (Kaunitz, Zhong and Kreiner, 2017). It is the revision of `football-odds-dispersion` on all twelve registered divisions.
- `football-favourites-pinnacle-value-all-divisions`: the reference is Pinnacle's price, with its margin taken out, for the favourite. Pinnacle is a low-margin bookmaker that takes large bets, so its price is a common estimate of the true probability.

Both rules bet on all twelve divisions in each week of each season, so they don't bet in bursts. Both are daily rules, so the portfolio rebalances each day, not each ISO week. That follows from the members, not from a separate choice.

## The claim

Two football rules that bet when the best price beats a reference price, held with equal weights, give a Sharpe ratio over cash above 0, and above that of `football-three-rules-equal`.

## The mechanism

A bookmaker's price is slow to move, or set for its own customers. When one bookmaker's price is above the price that the whole market, or a sharp bookmaker, gives, the bet has a positive expected value if the reference is accurate. Who loses: the bookmaker with the stale or generous price. In practice, such bookmakers limit the accounts of customers who win this way (Kaunitz, Zhong and Kreiner, 2017).

The two references are different. The consensus is a mean over many bookmakers. Pinnacle's price is one sharp bookmaker's. The two rules bet on some of the same matches, so their returns can be correlated. Equal weights read no variance, so the weights can't follow a poor estimate of risk.

## The sources

- Kaunitz, Zhong and Kreiner (2017), reviewed in `docs/literature/beating-the-bookies.md`: "Beating the bookies with their own numbers", arXiv 1710.02824. Its closing-odds backtest runs from 2005 to 2015, and it was published in October 2017. The member `football-odds-dispersion-all-divisions` has this source, with `sample_end: 2015` and `published: 2017`. A portfolio spec has no `source` field, so the portfolio has no `after the source` check.
- The Pinnacle check comes from the family `football-favourites-best-price`, after Angelini and De Angelis (2019), reviewed in `docs/literature/favourite-longshot-bias.md`.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`, for 1/N.

**Hindsight.** I saw the members' own records before I chose them. Both are rejected, and both have a small positive mean return a bet. So the choice is not free of hindsight. The portfolio is a fourth trial of a family that already had three, and its deflated Sharpe ratio counts only 1, because a portfolio spec has no `family` field (#1554).

## What the dependency graph says

The members bet on football matches, which have no ticker. So no edge of the dependency graph is about them, and the thesis uses none.

## The exact rule

- Strategies: `football-odds-dispersion-all-divisions` and `football-favourites-pinnacle-value-all-divisions`, each run with its own parameters, on its own divisions, by the betting replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, 1% of the sleeve a bet.
- The calendar is every date on which a member has a return. On a date when a member doesn't bet, its sleeve earns the bill rate.
- Weighting: `equal`, half to each sleeve, with no window.
- Rebalance: each day, the finest of the members' horizons.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash above 0, and above −0.08, the 1/N record of `football-three-rules-equal`. The position check will fail again, because each bet stakes 1% of a sleeve, so the unit will not be a candidate.

Refuted if the Sharpe ratio over cash is at or below 0. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level, its excess over cash is above 0, and it passes the position check.
