# Back the opponent of the team that kept three clean sheets

Draw: `draw-1213065812` (explore, sports betting, weekly).

## The claim

The opponent of a team that conceded no goal in each of its last three league matches is too long in its next match. A run of clean sheets is the most visible sign of a defence in good form. Bettors and the press read it as a strength that will continue, and the bookmakers shade their prices toward that view. But goals are rare, and their number in one match is mostly chance, so three clean sheets say less about a team's defence than they seem to. So in a match where one team conceded no goal in each of its last `min_clean: 3` league matches of the season, a bet on the other team to win at the best pre-match price earns more than the margin costs.

## The mechanism

People expect a short run to continue (the hot-hand belief), and they give a small sample more weight than its noise allows. Camerer (1989) found that the basketball point-spread market priced teams on a winning streak slightly too high. A run of clean sheets is a narrower test of this than a winning streak. A team can win by its attack, but a clean sheet is about the defence only. With a mean near 1.3 goals a match against it, a team of mean strength keeps a clean sheet in about 27% of its matches, and three in a row come about once in 50 runs of three by chance alone. A run that the odds read as news may be mostly noise. The bettors who lose to the rule are those who back the team because of the run, and the bookmaker who moves the price to balance them.

The counter-claim is strong. In this registry, `football-winning-streak-fade` backed the opponent of a team on a winning streak and was rejected. `football-goal-drought`, the mirror of this rule for the attack, backed the team that did not score in three matches and was also rejected, and the closing line moved away from its bets. A team with three clean sheets is often strong, so the rule will mostly back long prices, and the favourite-longshot bias makes long prices lose more than the margin. This rule differs from the winning-streak fade in which matches it picks: a 0–0 draw keeps a run of clean sheets going but ends a winning streak, and a 3–1 win ends the run but not a winning streak. It is a sibling of `football-winning-streak-fade` and `football-goal-drought`, not a revision of either, so its spec names no `family`.

## The sources

No paper or post read by this unit tests this rule in football. The rule is this unit's own, so its spec has no `source`. This run is unattended and uses no web search, so it reads only the registry and `docs/literature/`.

- Camerer, C. F. (1989). "Does the basketball market believe in the 'hot hand'?" *American Economic Review* 79(5), 1257–1261. The mechanism: the betting market's response to runs of results. Its literature issue is #2573.
- `docs/literature/favourite-longshot-bias.md` and `docs/literature/football-betting-efficiency.md`: the reason that a rule which backs long prices pays less than the mean margin.
- `football-winning-streak-fade` and `football-goal-drought`: the nearest rules in this registry.

## What the dependency graph says

The ticker reports in `docs/tickers/` that cover these divisions (D1 and SP1) give no edge from another series to a division's results, and P1, F2 and D2 have no report. The thesis uses no edge.

## The exact rule

- Tickers: the draw's suggested divisions, P1, F2, D2, D1 and SP1, from football-data.co.uk, on pre-closing odds.
- Recent matches: a team's league matches in the same division and season before the match date, in date order.
- Clean-sheet run: the team conceded no goal in each of its last `min_clean: 3` such matches, home or away. A team with fewer than three matches in the season so far has no run.
- Bet: when exactly one of the two teams has a clean-sheet run, bet one unit on the other team to win. When both or neither have one, no bet. The draw and the team with the run are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1, as in `football-heavy-defeat-rebound`.
- Benchmark: cash.
- Parameters: `min_clean: 3`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A loss near the margin with a negative closing line value, as in `football-winning-streak-fade`, would say that the market reads a run of clean sheets as news, not as noise.
