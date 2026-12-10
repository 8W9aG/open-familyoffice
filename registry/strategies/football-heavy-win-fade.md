# Back the opponent of a team that won its last match heavily

Draw `draw-1210164107`: an explore draw for a weekly strategy in the sports betting market. Its suggestions put first the divisions that no strategy uses much yet: F2, D2, E3, E2 and E0. This thesis was written before any test. The rule reads each team's last league match before each match date, and most league rounds are a week apart, which is the weekly horizon. A betting strategy is replayed match by match, on match dates.

## The claim

A team that won its last league match by three goals or more is too short in its next match, so its opponent is too long. Bettors read a big win as news about the team's strength, and the bookmakers shade their prices toward the money. But one score is mostly noise. So in a match where one team won its previous league match of the season by `min_margin: 3` goals or more and its opponent did not, back the opponent to win, one unit, at the best pre-match price among the individual bookmakers. On the five divisions of the draw (E0, E2, E3, D2 and F2), the return per unit staked is above 0.

## The mechanism

Bettors overrate recent results, and a vivid result more than a dull one (the hot-hand fallacy and the availability heuristic). A 4–0 win is the most vivid result a team can have, and the press repeats it all week. Public money is also known to lean toward the favourite and the team in form, and a big winner is often both. A bookmaker that shades the price of the popular side takes more of the public's money at little risk. The ones who lose to the rule are the bettors who back a team because it won big last time.

This is the mirror of `football-heavy-defeat-rebound`, which backed the team after a heavy defeat and was rejected: it lost 6.6% per unit, and its bets lost 3.4% of closing line value, so the late money read a heavy defeat as more news, not less. That is strong evidence against this thesis too: if the market reads a big margin as news about the beaten team, it likely reads it as news about the winner as well. The two rules differ in one way that could matter. Bettors back winners more than they oppose losers, so an overreaction to a win can push the price where an overreaction to a defeat does not. The test asks whether that asymmetry exists. A second difference cuts against the rule: the opponent of a big winner is often the weaker team, so the rule often backs the longer price, and the favourite–longshot bias makes long prices lose more per unit.

## The sources

No paper or post found by this unit tests this rule. The rule is this unit's own, so its spec has no `source`.

- Wheatcroft, E. (2020). "Profiting from overreaction in soccer betting odds." *Journal of Quantitative Analysis in Sports* 16(3), 193–209. The mechanism of overreaction to recent results. Its literature issue is #1467.
- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): the calibration of football odds and the favourite–longshot bias in the best price, the main risk to a rule that backs longer prices.
- `football-heavy-defeat-rebound`: the mirror rule on heavy defeats, in this registry.

## What the dependency graph says

Nothing. The graph has no page for a football division (`docs/tickers/` has none), and the rule reads only the matches before the date and the date's prices. The thesis uses no edge of the graph.

## The exact rule

- Tickers: E0, E2, E3, D2 and F2 from football-data.co.uk, on pre-closing odds.
- Previous match: a team's last league match in the same division and season before the match date. A team with no such match (the first match of its season) is not counted.
- Heavy win: the team won its previous match by at least `min_margin: 3` goals.
- Bet: when exactly one of the two teams had a heavy win in its previous match, bet one unit on the other team to win. When both or neither did, no bet. The draw and the big winner are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_margin: 3`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: the return per unit staked is above 0, and above the return of a random bet on the same matches.

Refuted: the return per unit staked is 0 or less, or the verdict is rejected. A small positive return that the harness cannot tell from luck also does not support the claim. A mean closing line value below 0 would say that the odds move further toward the big winner before kick-off, so the market does not overreact by kick-off.
