# Back the team that has not scored in three matches

Draw: `draw-1213054359` (explore, sports betting, weekly).

## The claim

A team that did not score in each of its last three league matches is too long in its next match. A run of matches without a goal is the most visible sign of a team in poor form. Bettors and the press read it as a fault that will continue, and the bookmakers shade their prices toward that view. But goals are rare, and their number in one match is mostly chance, so three blank matches say less about a team's attack than they seem to. So in a match where one team did not score in each of its last `min_blanks: 3` league matches of the season, a bet on that team to win at the best pre-match price earns more than the margin costs.

## The mechanism

People expect a short run to continue (the hot-hand belief), and they give a small sample more weight than its noise allows. Camerer (1989) found that the basketball point-spread market priced teams on a losing streak slightly too low. A goal drought is a sharper test of this than a losing streak. A team can lose matches by bad defence, but a drought is about the attack only, and with a mean near 1.3 goals a match, a team of mean strength fails to score in about 27% of its matches. Three blank matches in a row then come about once in 50 runs of three by chance alone. A drought that the odds read as news may be mostly noise. The bettors who lose to the rule are those who back against the team because of the drought, and the bookmaker who moves the price to balance them.

The counter-claim is strong. In this registry, `football-losing-streak`, `football-heavy-defeat-rebound` and the `football-cod-overreaction` family back teams after poor results, and each was rejected: their bets lost about the margin, and the closing line moved away from them. A team that does not score is often weak, so the rule will mostly back long prices, and the favourite-longshot bias makes long prices lose more than the margin. This rule differs from the losing streak in one way: a goalless draw keeps a drought going but ends a losing streak, and a 3–4 defeat ends a drought but not a losing streak. It is a sibling of `football-losing-streak`, not a revision of it, so its spec names no `family`.

## The sources

No paper or post read by this unit tests this rule in football. The rule is this unit's own, so its spec has no `source`. This run is unattended and uses no web search, so it reads only the registry and `docs/literature/`.

- Camerer, C. F. (1989). "Does the basketball market believe in the 'hot hand'?" *American Economic Review* 79(5), 1257–1261. The mechanism: the betting market's response to runs of results. Its literature issue is #2573.
- `docs/literature/favourite-longshot-bias.md` and `docs/literature/football-betting-efficiency.md`: the reason that a rule which backs long prices pays more than the mean margin.
- `football-losing-streak` and `football-heavy-defeat-rebound`: the nearest rules in this registry.

## What the dependency graph says

The ticker reports in `docs/tickers/` that cover these divisions (D1 and SP1) give no edge from another series to a division's results, and P1, F2 and D2 have no report. The thesis uses no edge.

## The exact rule

- Tickers: the draw's suggested divisions, P1, F2, SP1, D1 and D2, from football-data.co.uk, on pre-closing odds.
- Recent matches: a team's league matches in the same division and season before the match date, in date order.
- Goal drought: the team scored no goal in each of its last `min_blanks: 3` such matches, home or away. A team with fewer than three matches in the season so far is not in a drought.
- Bet: when exactly one of the two teams is in a goal drought, bet one unit on that team to win. When both or neither are, no bet. The draw and the other team are never bet.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1, as in `football-heavy-defeat-rebound`.
- Benchmark: cash.
- Parameters: `min_blanks: 3`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A loss near the margin with a negative closing line value, as in `football-losing-streak`, would say that the market reads a goal drought as news, not as noise.
