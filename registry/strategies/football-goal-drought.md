# Back the team that has not scored in three matches

Draw: `draw-1213054359` (explore, sports betting, weekly).

## In brief

- **Claim:** The odds overreact to a goal drought, so a team that scored no goal in each of its last three league matches is too long in its next match.
- **Rule:** Bet one unit at the best pre-match price on the only team of a match that scored no goal in each of its last three league matches of the season.
- **Result:** Sharpe -0.30 and -3.7% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 69.2%; rejected.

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

## The result

Rejected. Run on 2000-08-11 to 2026-05-24, 4,639 match dates, with 2,028 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -5.7% | Random bets: -9.4%; the favourite: -4.8% |
| Mean closing line value | -2.7% | 37.5% of the 1,087 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.30 | -3.7% a year, against bills' +1.9% a year |
| Max drawdown | -69.2% | — |
| Deflated Sharpe ratio | 0.066 | Level 0.95 |
| Mean gross exposure | 0.44% | Least 1% |

The claim is refuted. The bets lost 5.7% per unit staked, less than the bookmakers' mean margin of 7.5%, but more than zero. That is better than random bets at the same prices (-9.4%, p = 0.13) and a little worse than the favourite (-4.8%). So the team in a goal drought is priced about as fairly as any other bet, less the margin. The market does not mark it down enough to pay the margin back. StepM does not reject a zero alpha.

The closing line value is -2.7%, and only 37.5% of the bets beat the closing price. As with `football-losing-streak` and `football-heavy-defeat-rebound`, the odds move away from the team in the drought before kick-off, not toward it. The late money reads three blank matches as news, not as noise. The mean-odds forecast scores worse than the closing odds on log score and Brier score, as every pre-closing forecast does. This is the third rule in this registry that backs a team after poor form and loses about the same amount. The drought differs from a losing streak in which matches it picks, but not in the result.

## What the unit had to do without

- No data on why a team did not score: injured or sold forwards, or a change of manager. The closing line may price these.
- No shots or expected goals. With them, the rule could keep only droughts in which the team made chances, which is the case where the drought is most likely to be noise.
- Only league matches. Cup matches do not count in a drought, and a cup goal does not end one.
- One set of parameters, chosen before the test. No other value was run. The rule bets rarely (mean gross exposure 0.44%), so the bankroll figures are mostly the bill rate.

## Datasets that would help

Recorded under `wanted` in the spec: shots and expected goals for each match, which would separate a drought of bad finishing from one of no chances.

## Literature

The thesis cites Camerer (1989), whose literature issue is #2573. It cites no other new source, so no new literature issue is opened.
