# Back the underdog in English league matches moved to a Friday or a Monday

## Thesis

**The claim.** In the three top English divisions (E0, E1 and E2), a league match played
alone, or with one other match of its division, on a Friday or a Monday is nearly always a
match moved for live television. In those matches the underdog wins more often than the
bookmakers' prices say, so a bet on it at the best price returns more than the margin costs.

**The mechanism.** A televised match on a quiet evening gets more recreational bets than a
Saturday match among ten others: it is the only match on the screen. Recreational bettors
back the favourite and the better-known club more than the odds justify. A bookmaker that
sees one-sided money shades the favourite's price shorter, and can lengthen the underdog's
price to balance its book. If the shading moves the price more than the true chance moves,
the underdog's best price holds value. The bettors who back the favourite in these matches
lose to this rule.

**The sources.** No paper or post in `docs/literature/` tests televised matches or the day of
the week, except the midweek home advantage of Krumer and Lechner, which
`football-midweek-away` tested on Tuesday to Thursday matches and rejected. The
favourite-longshot bias reviews (`docs/literature/football-betting-efficiency.md`,
`docs/literature/calibration-sports-betting.md`) find the opposite tilt on average: longshots,
not favourites, are priced too short. So this thesis needs the television slot to reverse
the usual bias. Runs without a supervisor read no web pages, so the thesis rests on the
mechanism alone. It has no sample end and no publication date, and the backtest has no
"after the source" split.

**The dependency graph.** The graph has no edges to or from E0, E1 or E2
(`registry/graphs/all.json` and `registry/graphs/suggested-edges.json` name none of them),
and none of the three has a research report in `docs/tickers/`. So the thesis uses no edge,
and it takes no idea from a report.

**The exact rule.** For each match date, in each of E0, E1 and E2:

- A fixture is in a television slot when its date is a Friday or a Monday, and the
  division has at most `max_matches` = 2 fixtures on that date. The bound leaves out full
  rounds on public holidays, such as Good Friday, Easter Monday and a Boxing Day that falls on
  a Friday or a Monday. Those matches are not moved for television.
- The market probabilities are the mean of 1 over the pre-match odds across the individual
  bookmakers in football-data's files (not the Avg or Max summaries, and not the Betfair
  exchange), scaled to sum to 1. They are also the forecast for the scoring checks.
- The underdog is the team, home or away, with the lower market probability. When the two
  are equal, no bet is made.
- In a television slot, the rule bets one unit, 1% of the bankroll, on the underdog to win at
  its best pre-match price among those bookmakers. Draws and favourites aren't bet. No other
  match is bet.

The one free parameter is `max_matches`. It is set to 2 before the test, and it is not
tuned.

**The result expected.** About 2,000 to 3,000 bets from 2000 to 2026. A win rate for the
underdog some points above the rate that the market probabilities give, and a mean return a
bet above 0 at the best price, with a verdict of at least `candidate`.

**What refutes it.** A mean return a bet at or below that of price-matched random bets, or
below 0 at the best price. Or an underdog win rate within the noise of the rate that the
odds give. Either says the bookmakers do not shade televised favourites, or that the shading
is no larger than the true chance.
