# Back the favourite that lost its last match as the favourite

Draw: `draw-1215214804` (explore, sports betting, weekly).

## The claim

A team that was the favourite in its last league match and lost it is too long in its next match, when the market makes it the favourite again. One defeat of a strong team is mostly chance, but bettors read it as news. So when such a team is again the favourite, a bet on it to win at the best pre-match price earns more than the margin costs.

## The mechanism

People give a single recent result more weight than its noise allows (the hot-hand belief and its mirror, the belief that a stumble shows a fault). A favourite at a fair probability of 0.5 or more still loses about a quarter of its matches, so one defeat says little about its strength. But the defeat is the most visible fact about the team that week. Bettors who saw it back against the team, and a bookmaker that balances its book moves the price toward them. The bettors who lose to the rule are those who back the opponent because of the defeat.

This rule backs only favourites. The favourite-longshot bias (`docs/literature/favourite-longshot-bias.md`) makes favourites lose less than the margin, so the rule starts from the cheapest side of the market. The nearest rules in this registry differ from it:

- `football-losing-streak` and `football-heavy-defeat-rebound` back any team after poor results, mostly at long prices. Both were rejected.
- `football-cod-overreaction-favourites` backs a favourite after a month of results below its odds. It had a positive Sharpe ratio (+0.14) but was rejected. This rule asks a sharper question: does one defeat that the odds called unlikely move the next price too far?

This rule is a sibling of these units, not a revision of one, so its spec names no `family`.

## The sources

No paper or post read by this unit tests this rule in football. The rule is this unit's own, so its spec has no `source`. This run is unattended and uses no web search. It reads only the registry and `docs/literature/`.

- Camerer, C. F. (1989). "Does the basketball market believe in the 'hot hand'?" *American Economic Review* 79(5), 1257–1261. The mechanism: the betting market's response to runs of results. Its literature issue is #2573.
- `docs/literature/favourite-longshot-bias.md` and `docs/literature/football-betting-efficiency.md`: why a rule that backs favourites pays less than the mean margin.
- `football-cod-overreaction-favourites`, `football-losing-streak` and `football-heavy-defeat-rebound`: the nearest rules in this registry.

## What the dependency graph says

The draw's divisions, P1, F2, E1, D2 and G1, have no research report in `docs/tickers/`, and the graph gives no edge from another series to a division's results. The thesis uses no edge.

## The exact rule

- Tickers: the draw's suggested divisions, P1, F2, E1, D2 and G1, from football-data.co.uk, on pre-closing odds.
- Fair probability: the mean of each outcome's inverse odds across the individual bookmakers in the file, scaled so that the three sum to 1 (the forecast of `football-heavy-defeat-rebound`).
- Previous match: a team's last league match in the same division and season before the match date.
- Upset: in its previous match, the team's fair probability to win was at least `min_prob: 0.5`, and it lost. A team with no previous match in the season, or whose previous match had no prices, has no upset.
- Bet: when a team with an upset has a fair probability to win of at least `min_prob: 0.5` in the fixture, bet one unit on it to win. Two teams cannot both be above 0.5, so at most one bet a match. The draw and the other team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Benchmark: cash.
- Parameters: `min_prob: 0.5`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, a mean closing line value above 0, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A return near that of all favourites at the best price, with a closing line value near 0, would say that the market prices one upset correctly.
