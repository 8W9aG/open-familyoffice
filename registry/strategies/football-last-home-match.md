# Back the home team in its last home match of the season

## Thesis

**The claim.** In each team's last home league match of the season, the home team wins more
often than the bookmakers' prices say, so a bet on it at the best price returns more than the
margin costs. The test takes five divisions that few units in the registry use: League One and
League Two (E2, E3), Ligue 2 (F2), Serie B (I2) and the Primeira Liga (P1).

**The mechanism.** The last home match is a fixture of its own for the home club. The club
says goodbye to its fans, gives a lap of appreciation, and often says goodbye to players at
the end of their contracts. The crowd is large and the players have a reason to play well in
front of it. The away team has no such reason: it plays one more away trip, and in the last
weeks many away teams have nothing to play for. The bookmakers price the teams' strength and
the usual home advantage, and give no special price to the last home match. If the home side
plays harder than usual, the bettors who back the away team and the draw lose to this rule.

**The sources.** No paper or post in `docs/literature/` tests the last home match. Runs
without a supervisor read no web pages, so the thesis rests on the mechanism alone. It has no
sample end and no publication date, and the backtest has no "after the source" split.

**The dependency graph.** The graph has no edges to or from E2, E3, F2, I2 or P1
(`registry/graphs/all.json` and `registry/graphs/suggested-edges.json` name none of them). Of
the five divisions, only E3 has a research report (`docs/tickers/E3.md`, `data_through`
2026-05-02). Its section 4 counts outcomes and margins and finds no calendar effect at the
end of the season. So the thesis uses no edge, and it takes no idea from a report.

**The exact rule.** For each fixture on a match date, in each of E2, E3, F2, I2 and P1:

- The division's size `n` is the number of different teams in the division's matches before
  the date in the same season.
- The fixture is the home team's last home match when the home team played exactly `n − 2`
  home league matches before the date in the same season. In a double round robin of `n`
  teams, each team plays `n − 1` home matches, so this one is the last.
- The rule bets only when `n` is 12 or more. Before every team has played once, `n` is too
  small, and a count of `n − 2` could come early in the season.
- The bet is one unit, 1% of the bankroll, on the home team to win, at the best pre-match
  price among the individual bookmakers in football-data's files (not the Avg or Max
  summaries, and not the Betfair exchange). Draws and away teams aren't bet. No other match
  is bet.
- The forecast for the scoring checks is the mean pre-match odds of the same bookmakers, as
  probabilities scaled to sum to 1.

The rule has no free parameter. The bound of 12 teams only keeps the count from firing in the
first round: the smallest of the five divisions has had 16 teams or more in each season.

**The result expected.** About 4,000 bets over the seasons with odds. A home win rate some
points above the rate that the mean odds give, and a mean return a bet above 0 at the best
price, with a verdict of at least `candidate`.

**What refutes it.** A mean return a bet at or below the margin's cost, that is, near −3% to
−5%, the same as backing every home team. Or a home win rate within the noise of the rate
that the odds give. Either says the bookmakers already price the last home match, or that
the farewell does not change the result.
