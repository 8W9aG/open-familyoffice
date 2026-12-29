# Back the draw when a team has drawn its last three matches

Draw: `draw-1229230556` (explore, sports betting, weekly).

## The claim

A match involving a team that has drawn its last three league matches has an underpriced draw. A streak of three consecutive draws is rare and salient. Bettors who expect a streak of ties to break — the gambler's fallacy — avoid backing the draw and lean toward a decisive result, and bookmakers shade the draw price slightly longer to balance the book. Yet a team's next match result is largely independent of a short streak, and a team that just played three draws may even have a low-event style that keeps draws slightly more likely than average. So in a match where at least one team drew each of its last `min_draws: 3` league matches of the same division and season, a bet on the draw at the best pre-match price among individual bookmakers earns more than the margin costs.

## The mechanism

Two behavioural biases push recreational money away from the draw after a streak of draws. First, people expect a short run of an unusual outcome to reverse — the gambler's fallacy (Tversky and Kahneman 1971; Terrell 1994). After three consecutive ties, a casual bettor treats a fourth tie as unlikely ("they are due a win or a loss") and bets on either the home side or the away side. Second, football bettors already show an aversion to backing draws ("fear of the draw", Lezana 2026), preferring to pick a winner. When both effects act together on a visible three-draw streak, recreational action tilts toward home and away wins, leaving the draw price slightly too long. The bettors who lose to the rule are those who fade the draw streak on the home or away win, and the bookmakers who lengthen the draw to balance liability.

The counter-claim is strong. In this registry, `football-draw-prone-teams` (which backs the draw when both teams drew at least five of their last ten matches in P1, F2, SP2, I2 and G1) and its revisions were rejected, losing near the margin. `football-close-match-draws` and `football-draw-fade-england` also found draw prices close to efficient. Bookmakers set opening and pre-closing odds from statistical models that do not suffer from the gambler's fallacy, and sharp bettors can take any obvious drift in the draw price before Friday or Tuesday afternoon. This rule differs from `football-draw-prone-teams` in both its signal (a short consecutive-draw streak of three matches by either team, testing the gambler's fallacy rather than a ten-match rolling draw rate by both teams) and its universe (T1, EC, SC1, SC0 and N1), so it is an explore strategy with no `family`.

## The sources

No paper or post read by this unit tests this consecutive-draw rule in football. The rule is this unit's own, so its spec sets no `source`.

- Tversky, A. and Kahneman, D. (1971). "Belief in the law of small numbers." *Psychological Bulletin* 76(2), 105–110. The cognitive mechanism: expecting short runs to reverse.
- Terrell, D. (1994). "A test of the gambler's fallacy: evidence from pari-mutuel games." *Journal of Risk and Uncertainty* 8(3), 309–317. Evidence of the gambler's fallacy in betting markets.
- Lezana (2026). "Fear of the draw and profit opportunities in football betting." Literature issue #1590. The draw-aversion mechanism in football betting.
- `docs/literature/football-betting-efficiency.md` and `docs/literature/favourite-longshot-bias.md`: evidence on bookmaker calibration and margin across European football leagues.

## What the dependency graph says

None of the five divisions (`T1`, `EC`, `SC1`, `SC0`, `N1`) has a ticker report in `docs/tickers/` or an edge in `registry/graphs/all.json`: the dependency graph covers daily price and macro series, not match tables. The thesis uses no graph edge.

## The exact rule

- Tickers: the draw's five suggested divisions — Turkish Süper Lig (`T1`), English National League (`EC`), Scottish Championship (`SC1`), Scottish Premiership (`SC0`) and Dutch Eredivisie (`N1`) — from `football-data`, on pre-closing odds.
- Consecutive-draw streak: for each team, the number of its immediately preceding league matches in the same division and season before the match date that ended in a draw (`home_goals == away_goals`). Any win or loss resets the count to `0`, and each new season starts at `0`.
- Bet: when at least one of the two teams in the fixture has a consecutive-draw streak of at least `min_draws: 3`, bet one unit (`unit_stake: 0.01`, 1% of the bankroll) on the draw. Home wins, away wins and fixtures where neither team is on a three-draw streak are not bet.
- Price: the best pre-match draw price among the individual bookmakers in football-data's files (not the `Avg` or `Max` summaries and not the Betfair exchange — the `BOOKS` list of `football-favourites-best-price`).
- Forecast for the scoring checks: the mean pre-match inverse odds across the same individual bookmakers, scaled to sum to 1, as in `football-heavy-defeat-rebound`.
- Benchmark: cash.
- Parameters: `min_draws: 3`, `unit_stake: 0.01`. Both are chosen before the test; no other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above `0` after the best-price margin, a positive mean closing line value (late money moving toward the draw), and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below `0`, or a `rejected` verdict. A loss near the bookmaker margin with flat or negative closing line value would show that bookmakers do not underprice draws after a three-draw streak.
