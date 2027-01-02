# Two football rules that bet when a price beats a reference price, with equal weights

Draw `draw-1211093412`: a revise draw for `football-three-rules-equal`, a portfolio in the sports betting market. This thesis was written before any test.

## In brief

- **Claim:** Two football rules that bet when the best price beats a consensus or Pinnacle price give a Sharpe ratio over cash above 0 with equal weights.
- **Rule:** Hold `football-odds-dispersion-all-divisions` and `football-favourites-pinnacle-value-all-divisions` at half of the bankroll each, rebalanced each day.
- **Result:** Sharpe +0.54 and +7.7% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 33%; candidate.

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

## The result

The test: `scripts/backtest_portfolios.py --betting football-price-beats-reference-equal`, one run, through the betting-portfolio harness, on a scratch store. The store had the football-data matches of 6 December 2026, after #1443, for all twelve divisions, and FRED's DTB3. The calendar has 6,312 match dates from 2000-08-11 to 2026-05-31, about 25.8 years, with 10,246 bets: 8,284 from `football-favourites-pinnacle-value-all-divisions` and 1,962 from `football-odds-dispersion-all-divisions`. Idle cash earns the three-month bill rate.

To compare on the same data, I ran `football-three-rules-equal` again on a copy of the same store. It gave the figures of its 2026-12-06 note again: +42.3% in all, a Sharpe ratio over cash of −0.08 and a drawdown of 15.3%. That run's record is not committed.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.998 against the level 0.95, over 1 trial. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess over cash is +0.000253 a period. The position check failed: the mean gross exposure is 0.81%, under the least of 1%. That check alone stops a candidate.

| Metric | This portfolio | `football-three-rules-equal` | Cash |
| --- | --- | --- | --- |
| Return in all | +577% | +42.3% | +61.2% |
| A year | +7.69% | +1.38% | +1.87% |
| Volatility | 11.2% | 4.5% | |
| Max drawdown | −33.0% | −15.3% | |
| Sharpe ratio over cash, a year | +0.55 | −0.08 | |
| Sharpe ratio over cash, to 2016 / after 2016 | +0.37 / +0.92 | −0.02 / −0.22 | |
| Sharpe ratio over cash, from 2020 | +0.72 | −0.24 | |
| Bets | 10,246 | 1,312 | |

| Sleeve | Sharpe ratio over cash, a year | Volatility, a year | ROI a bet | Share of the risk |
| --- | --- | --- | --- | --- |
| `football-favourites-pinnacle-value-all-divisions` | +0.47 | 18.6% | +2.7% | 70.5% |
| `football-odds-dispersion-all-divisions` | +0.31 | 11.8% | +4.9% | 29.5% |

The two sleeves' returns have a correlation of +0.03. Both sleeves beat the closing line: a mean closing line value of +2.1% on 63.5% of the Pinnacle bets, and +9.6% on 88.0% of the consensus bets that have a closing price. Both beat a random bettor at the same prices, with p = 0.001. Each fails the log-score and Brier-score checks against the closing prices. Those checks score the rule's probabilities, and these rules don't make probabilities of their own.

**The thesis held.** The Sharpe ratio over cash is +0.55 a year, above 0 and above the −0.08 of `football-three-rules-equal` on the same data. It is positive before and after 2016. The change of members addressed the cause that the three earlier trials found: the old members had no edge, and these two do on this data. The sleeves don't bet in bursts, and their returns are close to uncorrelated, so 1/N gave a Sharpe ratio above each sleeve's.

Three cautions make the result weaker than its deflated Sharpe ratio says:

- **Hindsight in the choice of members.** I read the members' records before I chose them. The Pinnacle member is one of 7 trials in its family `football-favourites-best-price`, and its own deflated Sharpe ratio over those trials is 0.171. The consensus member's is 0.818 over 2 trials. This portfolio's deflated Sharpe ratio counts 1 trial, because a portfolio has no `family` (#1554). Over the 4 trials of its family, and the members' own trials, it would be lower.
- **The data end before the rule can trade.** Football-data says that Pinnacle's odds are out of date from 23 July 2025, so the Pinnacle sleeve stops betting then. A live portfolio would need Pinnacle's current prices.
- **Bookmakers limit winners.** Kaunitz, Zhong and Kreiner (2017) had their accounts limited within months. The backtest assumes that each best price takes the stake.

There is no `source` on a portfolio, so there is no `after the source` check for the portfolio. The consensus member's own record splits at Kaunitz, Zhong and Kreiner's sample end, 2015-12-31. Its Sharpe ratio a period is +0.29 before and +1.19 after, so its edge held after the source's date.

## What it did without

- **Its family's trials.** A portfolio spec has no `family` field, so the deflated Sharpe ratio counts 1 trial, and not the three earlier weightings of `football-three-rules-hrp`'s members. #1554 asks for portfolio families.
- **Levered sleeves.** Each bet stakes 1% of a sleeve, so the mean exposure is 0.81%, just under the position check's 1%. #1535 asks to judge low-exposure units against the same time in the market.
- **Pinnacle's prices after July 2025.** Football-data's Pinnacle columns are out of date from 23 July 2025.

## Literature issues opened

None. Kaunitz, Zhong and Kreiner (2017) are reviewed in `docs/literature/beating-the-bookies.md`, Angelini and De Angelis (2019) in `docs/literature/favourite-longshot-bias.md`, and DeMiguel, Garlappi and Uppal (2009) in `docs/literature/optimal-versus-naive-diversification.md`.

## Note, 2026-12-15: protocol version 12

From 2026-12-15 (#3123), the verdict's position check judges a discrete event run on its bets or filled orders, not on its mean gross exposure. One bet or filled order passes it. The DSR, StepM and the excess check still read the run's excess over the bills. A portfolio of only betting or contract sleeves is judged the same way. On the rerun, the portfolio placed 10,246 bets, with a mean gross exposure of 0.81%. Its returns are the same as before. The position check was its only failed check, so the verdict moves from "rejected" to "paper trade". #3173 is its paper.

**Note, 2026-12-31 (#5044): the verdict is now "candidate".** The members were chosen with their records known. The spec now says so with `chosen_by_results: 2026-12-11`. The verdict can't be above candidate until returns after that day pass the checks on their own. No other check changed, and the returns are the same.
