# Back the home team in its last home match of the season

## In brief

- **Claim:** The home team wins its last home match of the season more often than its price says.
- **Rule:** Back the home team at the best pre-match price in its last home league match, in E2, E3, F2, I2 and P1.
- **Result:** Sharpe -0.05 and +0.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 64%; rejected.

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

## The result

Rejected. Run on 2000-08-12 to 2026-05-16, 5,201 days, with 2,610 bets: one in each team's
last home match of each season with prices. That is 600 bets in E2 and in E3, 493 in F2, 474
in I2 and 443 in P1. The expected count of about 4,000 in the thesis was too high: it counted
more teams than the five divisions have.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -0.6% | Price-matched random bets: -9.4% (p = 0.001); the favourite at the average price: -6.0% |
| Mean closing line value | -1.0% | 44.9% of the 1,390 bets with a closing price beat it |
| Bankroll Sharpe ratio | -0.05 | +0.3% a year, against bills' +1.9% a year |
| Max drawdown | -64.1% | The cap is 50% |
| Deflated Sharpe ratio | 0.39 | Level 0.95, over 1 trial |

The harness reports the rows above (`backtests/football-last-home-match.json`). The rows below
come from a script that replays the same rule on the same matches, and it gives the same
2,610 bets and the same -0.6%. It also backs every other home team of the five divisions at
the best price, for a comparison. The implied rate is the mean of the home probability from
the mean odds, scaled to sum to 1.

| Matches | Bets | Home wins | Implied | Return per unit staked |
| --- | --- | --- | --- | --- |
| Last home match | 2,610 | 46.3% | 43.8% | -0.6% |
| Every other home match | 53,840 | 43.6% | 43.2% | -4.5% |

**Did the thesis hold?** In part. In the last home match the home team won 2.5 points more
often than its price said, against 0.4 points in the other home matches. With 2,610 bets the
standard error of a win rate is about 1.0 point, so the gap is about 2.6 standard errors. The
return per unit staked, -0.6%, is about 4 points better than the -4.5% of every other home
team at the same books. But the claim was that the bet returns more than the margin costs,
and it does not: the return is below 0, and the deflated Sharpe ratio is far below its level.
So the thesis is refuted as a bet. The farewell effect that it names may be real, but in these
divisions it is smaller than the margin left at the best price.

The closing line value is -1.0%, and only 44.9% of the bets beat the closing price. So the
price of the home team did not shorten before kick-off: the late money did not see the effect
either, or the best pre-closing price was already above the closing price.

**By division.** The return was +10.9% in F2, +2.5% in P1, -0.2% in E2, -2.2% in I2 and
-11.6% in E3. With 443 to 600 bets in each, a return a bet has a standard error of about 5 to
6 points, so these differ by noise as much as by division. A rule that kept only F2 and P1
would be a new trial in this family, chosen after the test, and this unit does not run one.

**The bankroll.** The drawdown of 64% is from the bets' timing: the 2,610 bets all fall in the
last weeks of each season, so a bad end of a season loses many bets of 1% at once. The
bankroll is in the market on only 278 of the 5,201 days.

**What the unit did without.**

- A source. No paper or post in `docs/literature/` tests the last home match, and this run
  read no web pages. So the backtest has no "after the source" split.
- The fixture list. The rule finds the last home match from a count of home matches and the
  number of teams, not from the schedule. A division of fewer than 12 teams, or a season cut
  short, as E2 and E3 were in 2019/20, gives no bet.
- Attendance and stakes. The rule bets every last home match, with no test of the crowd or of
  what each team still plays for. The match attendance under `wanted` would test whether the
  farewell crowd is the cause.

**Literature issues opened:** none. The thesis cites no source outside the repo.
