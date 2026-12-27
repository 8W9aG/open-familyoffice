# Three daily football rules that bet above the bookmakers' consensus, with equal weights

Draw `draw-1227051622`: an explore draw for a daily portfolio in the sports betting market. This thesis was written before any test.

The draw suggested `football-cod-overreaction-deciles`, `football-draw-prone-teams-market-blend`, `usdjpy-gotobi-tokyo-fix`, `wdc-hyperscaler-capex-lead` and `wdc-pc-decoupling-spread`, with `equal` weighting. The weighting is the draw's own.

## The members

The rule that chooses the members does not read their results. It takes the daily football rules that pass each of these conditions:

- The rule bets only when the best price of a bookmaker that the files name is above a fair price from the consensus of the bookmakers.
- The consensus is the only reference. A rule whose reference is Pinnacle's price is out, because football-data says that this price is out of date from 23 July 2025. A rule whose reference is partly a team's own record is out too.
- It bets with bookmakers and not on an exchange.
- It is the newest such rule of its family, so no idea is counted twice.

Three rules pass, one from each of three families:

- `football-odds-dispersion-named-books`: any outcome, on twelve divisions, when the named price beats the consensus by a margin of 0.05 in probability.
- `football-favourites-shin-consensus`: favourites in Italy and Greece, when the named price beats the consensus after Shin's method removes the margin.
- `football-low-scoring-close-draws-fair-price`: the draw in even matches between low-scoring teams, on five divisions, when the named price beats the consensus after the margin is removed.

The draw's suggestions are left out:

- `football-cod-overreaction-deciles` and `football-draw-prone-teams-market-blend` do not use the consensus alone, so they fail the second condition. Each lost its whole bankroll in its own record.
- `usdjpy-gotobi-tokyo-fix` acts hourly, and would make the portfolio hourly. The draw's horizon is daily.
- The two `WDC` rules hold one stock. They share no mechanism with the three rules here.

## The claim

With an equal share of one bankroll each, the three rules together have a Sharpe ratio over cash above that of the best of them alone, on the same calendar.

## The mechanism

- **Why each rule should earn.** The mean of many bookmakers' prices is a good estimate of the true probability. One bookmaker can be slow to move its price, or can set it for its own customers. When its price is above the fair price, the bet has a positive expected value.
- **Who loses.** The bookmaker with the slow or generous price. In practice, it limits the accounts of customers who win this way (Kaunitz, Zhong and Kreiner, 2017).
- **Why the three together.** They bet on different outcomes: mostly long prices, short prices and draws. A result in one match says almost nothing about a result in another. So the risks should cancel in part, while the small premiums add up.
- **Why equal weights.** Each rule seldom bets, so a trailing window holds mostly idle days. A variance from such a window is a poor guide. Equal weights read no variance.

The counter-claim is strong. The three rules share one engine, a stale price in one data file. If the named price and the consensus were not on offer at one time, all three fail together. Equal weights also give a third of the bankroll to the draw rule, which placed only 25 bets in 26 years.

## The sources

- Kaunitz, Zhong and Kreiner (2017), reviewed in `docs/literature/beating-the-bookies.md`: the consensus rule. Its closing-odds backtest ends in 2015.
- Štrumbelj (2014), reviewed in `docs/literature/shin-betting-odds.md`: Shin's method gives better probabilities from football odds than a plain division.
- Angelini and De Angelis (2019), reviewed in `docs/literature/football-betting-efficiency.md`: the leagues and price ranges of the favourites rule. Its data end in 2017.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often fail to beat equal weights out of sample.

No source tests this combination. A portfolio spec has no `source` field, so there is no `after the source` split.

## What the dependency graph says

Nothing. The members bet on football matches, which have match rows and no daily bars. So the graph has no edge into them, and the thesis uses none.

## The exact rule

- **Members:** the three rules above, each run alone with its own parameters, on its own divisions. Each bet stakes 1% of its sleeve.
- **Weighting:** `equal`, a third of the bankroll to each sleeve, with no window.
- **Rebalance:** each match date, because each member is daily.
- **Calendar:** every date on which a member has a return. A sleeve with no bet earns the bill rate.
- **Benchmark:** cash, the three-month bill rate.

## Hindsight

- **The members' records were read before this thesis.** The conditions above do not read results, but I wrote them with the results known. `football-odds-dispersion-named-books` has the verdict "paper trade", and the other two are rejected. So the spec sets `chosen_by_results: 2026-12-27`, and the verdict can't be better than "candidate" today (#4253).
- **A near relative exists.** `football-price-beats-reference-equal` holds an earlier rule of the consensus family beside a Pinnacle rule. A portfolio spec can't name its family (#1554), so the deflated Sharpe ratio counts one trial here. That is too few.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash near +0.9 a year, a little above that of `football-odds-dispersion-named-books` alone. I expect that rule to carry more than 80% of the risk. I expect the draw rule to change almost nothing.

Refuted if the portfolio's Sharpe ratio over cash is at or below the best member's on the same calendar. I also report the span from 2023, when the files name fewer bookmakers and the rules seldom bet. That span is a reading and not a second test. The rules don't change after the test, whatever the result.
