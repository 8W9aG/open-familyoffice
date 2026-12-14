# Back the opponent of a champion that has already clinched the title

## In brief

- **Claim:** A champion that has already clinched its title has no reason to win, so its opponent's price is too long.
- **Rule:** In each later league match of the champion, bet 1% on its opponent to win at the best pre-match price, in twelve divisions.
- **Result:** Sharpe +0.03 and +1.7% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 34%; rejected.

## Thesis

### The claim

When a team has won its league before the season ends, it can't lose the title. Its remaining league matches are worth nothing to it. The bookmakers price it on its strength over the season, so its opponent wins more often than the opponent's price says. Backing the opponent at the best pre-match price returns more than its cost.

### The mechanism

A champion that has clinched the title has no reason to take risks for points. It rests its best players, it plays its reserves before a cup final or a European match, and its players celebrate. Its opponent can still be playing for a place, or for survival. The bookmakers set the price mostly from the season's results, which say that the champion is the strongest team. The public also likes to back the champion, so a bookmaker can keep its price short at little risk. Those who lose to the rule are the bettors who back the champion because of its season.

Three things cut against the rule:

- The champion is almost always the favourite, so the rule backs longer prices. The favourite–longshot bias makes long prices lose more for each unit than short ones (`docs/literature/football-betting-efficiency.md`, `docs/literature/favourite-longshot-bias.md`).
- The table is public, and a bookmaker can see that a title is decided as easily as this rule can. The news that a champion rests its players is often public before the pre-closing price.
- The bets are few: one champion a season at most, and only in its matches after the title is decided. Many titles are decided on the last day or not before the season ends, which leaves no bet.

The rule is near to `football-leader-fade-run-in` (rejected), which backs the opponent of the leader in its last quarter of the season in five second divisions. A champion that has clinched the title is always the leader, and nearly always in its run-in. So in those five divisions, this rule's bets are a subset of that unit's bets. The mechanism is different: that unit says that the leader is too popular, and this unit says that the champion has no reason to win. This is an explore draw, and the rule isn't a revision of that unit, so the spec names no `family`. The overlap is a reason to treat a positive result with caution. `football-match-significance` (rejected) backs a team with something to win against an opponent with nothing at stake. It bets the other side of a few of the same matches, and only in England.

### The sources

No paper or post found by this unit tests this rule. The rule is this unit's own, so its spec has no `source`. This run is unattended, so no new source was searched for.

- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): the calibration of football odds and the favourite–longshot bias in the best price, the main risk to a rule that backs longer prices.
- `docs/literature/favourite-longshot-bias.md`: the same bias across betting markets.
- `football-leader-fade-run-in` and `football-match-significance` in this registry, as above.

### What the dependency graph says

Nothing. The graph reads daily series, and a match table isn't one. `docs/tickers/D1.md` says that `registry/graphs/all.json` has no edge into or out of D1, and no other division has a node. The thesis uses no edge of the graph.

### The exact rule

- Tickers: the twelve registered divisions E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and P1 from football-data.co.uk, on pre-closing odds. G1 is left out: from 2019/20 the Greek league ends with play-off rounds after its regular season, and in those seasons the number of rounds is not `2 × (teams − 1)`.
- Table: each division's table for the season, from the league matches before the match date. A win gets 3 points and a draw 1. Points deductions aren't in the data.
- Rounds: a season has `2 × (teams − 1)` rounds, where teams is the number of teams seen in the division's season. A team's remaining matches are the rounds less the matches that it has played, and never fewer than 0.
- Champion: the leader on points has clinched the title when its points are more than the points of each other team plus 3 for each of that team's remaining matches. A tie on points is not a clinch, because the tie-breaks differ from league to league. As a guard against a table with too few teams early in the season, every team must have played at least `teams − 1` matches, half the season. No title can be decided before that.
- Bet: in each match of a champion that has clinched the title, bet one unit on its opponent to win. The draw and the champion are never bet. Other matches aren't bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). The stake is 1% of the bankroll for each unit.
- No parameters are fitted. The clinch is arithmetic.

### The result expected, and what would refute it

Expected: a mean return a bet above zero at the best price, and a Sharpe above that of bills, over 2000 to 2026. The bets are few, so the DSR may not pass even if the mean is positive.

Refuted: a mean return a bet at or below zero, or a return no better than that of backing every opponent of the leader in its run-in (`football-leader-fade-run-in`, −4.8% a year).

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 6,323 match dates, with 446 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +1.5% | Price-matched random bets: −9.0% (p = 0.064); the favourite: −5.5% |
| Mean bookmaker margin | 7.5% | — |
| Mean closing line value | −2.6% | 41.5% of the 265 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | +0.03 | +1.7% a year, against bills' +1.9% a year |
| Max drawdown | −33.8% | — |
| Deflated Sharpe ratio | 0.556 | Level 0.95, over 1 trial |
| Mean gross exposure | 0.07% | In the market on 318 of the 6,323 match dates |

The thesis is not refuted, and it is not shown either. By the refutation set before the test, the rule passes both parts: its bets returned +1.5% per unit staked, above zero, and it did better than `football-leader-fade-run-in` (−4.8% a year, −12.7% per unit). The return is 10.5 points above price-matched random bets, but with 446 bets that is only p = 0.064 against them. The expected result also asked for a Sharpe above that of bills, and the rule earned +1.7% a year against bills' +1.9%. StepM does not reject zero, and the deflated Sharpe ratio is 0.556 against the level 0.95.

Two things argue against reading the +1.5% as an edge. First, the closing line value is −2.6%, and only 41.5% of the bets beat the closing price. The closing line value is the bet's price times the closing probability, with the margin taken out, less 1. So, on the closing odds, the opponent's chance was lower than the price that the rule took said, and the bets were worth 2.6% less than their stake. The close doesn't agree that the champion's opponents are too long. Second, the bets are few and at long prices (from 1.60 to 48.75). A few long winners make the mean, and the drawdown of 33.8% on a bankroll that is in the market on 5% of its match dates shows how much the result depends on them.

The position check fails, as it does for every rule that bets on few days: the mean gross exposure is 0.07%, and most of the bankroll's days earn the bill rate. The mean-odds forecast scores worse than the closing odds on log score and Brier score, as every pre-closing forecast does.

No `source` is set, so the harness has no after-the-source check for this unit.

## What the unit had to do without

- No points deductions. The table is built from results only, so in a season where a club lost points, the rule's clinch date can differ from the official one.
- No team sheets. The mechanism, that the champion rests its players, can't be tested directly. A rule that bet only when the champion's usual starters were rested would test it.
- No tie-breaks. A tie on points is never a clinch, so a title decided on goal difference or head-to-head with matches left gives no bet.
- G1 is left out, because its seasons from 2019/20 end with play-off rounds that the round count can't hold.
- Only pre-closing prices. The closing line value says the close is already shorter on the rule's side, and the harness doesn't bet at the close.

## Datasets that would help

Recorded under `wanted` in the spec: each league's points deductions, which would make the clinch match the official table, and each league's starting line-ups, which would test the mechanism directly.

## Literature

The thesis cites `docs/literature/football-betting-efficiency.md` and `docs/literature/favourite-longshot-bias.md`, both reviewed. This run was unattended and searched no new source, so no literature issue was opened.
