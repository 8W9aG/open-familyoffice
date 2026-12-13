# Back the opponent of the team that kept three clean sheets

Draw: `draw-1213065812` (explore, sports betting, weekly).

## In brief

- **Claim:** The odds overrate a team that conceded no goal in each of its last three league matches, so its opponent is too long.
- **Rule:** Bet one unit at the best pre-match price on the opponent of the only team in a match that kept a clean sheet in each of its last three league matches of the season.
- **Result:** Sharpe -0.56 and -7.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 89.6%; rejected.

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

## The result

Rejected. Run on 2000-08-11 to 2026-05-24, 4,639 match dates, with 2,100 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -10.5% | Random bets: -9.2%; the favourite: -4.8% |
| Mean closing line value | -4.4% | 35.4% of the 1,054 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.56 | -7.6% a year, against bills' +1.9% a year |
| Max drawdown | -89.6% | — |
| Deflated Sharpe ratio | 0.002 | Level 0.95 |
| Mean gross exposure | 0.45% | Least 1% |

The claim is refuted. The bets lost 10.5% per unit staked, more than the bookmakers' mean margin of 7.5%. That is a little worse than random bets at the same prices (-9.2%, p = 0.66) and much worse than the favourite (-4.8%). So the opponent of a team with three clean sheets is not too long. If anything, it is a little too short, which is the favourite-longshot bias at work on the long prices that the rule backs. StepM does not reject a zero alpha.

The closing line value is -4.4%, and only 35.4% of the bets beat the closing price. This is worse than `football-goal-drought` (-2.7%). The odds move toward the team with the run before kick-off, not away from it. The late money reads three clean sheets as news about the defence, not as noise. The mean-odds forecast scores worse than the closing odds on log score and Brier score, as every pre-closing forecast does. With `football-winning-streak-fade` and `football-goal-drought`, this is the third rule in this registry that bets against the hot hand in football and loses at least the margin. The market does not overreact to a short run of results, whether the run is of wins, of goals or of clean sheets.

## What the unit had to do without

- No data on why a team kept clean sheets: a new goalkeeper or manager, or weak opponents. The closing line may price these.
- No shots or expected goals against. With them, the rule could fade only the runs in which the team allowed many chances, which is the case where the run is most likely to be luck.
- Only league matches. Cup matches do not count in a run, and a cup goal against does not end one.
- One set of parameters, chosen before the test. No other value was run. The rule bets rarely (mean gross exposure 0.45%), so the bankroll figures are mostly the bill rate and the losses on the bets.

## Datasets that would help

Recorded under `wanted` in the spec: expected goals against for each match, which would separate a run of clean sheets earned by allowing few chances from one earned by the opponents' poor finishing.

## Literature

The thesis cites Camerer (1989), whose literature issue is #2573. It cites no other new source, so no new literature issue is opened.
