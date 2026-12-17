# Back the underdog in English league matches moved to a Friday or a Monday

## In brief

- **Claim:** In English league matches moved to a Friday or a Monday for television, the underdog wins more often than its price says.
- **Rule:** Back the underdog at the best pre-match price in each E0, E1 and E2 match on a Friday or a Monday with at most 2 matches of its division that day.
- **Result:** Sharpe -0.22 and -2.1% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 64%; rejected.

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

## The result

Rejected. Run on 2000-08-12 to 2026-05-24, 4,571 days, with 1,509 bets: 550 in E0, 656 in
E1 and 303 in E2. The expected count of 2,000 to 3,000 in the thesis was too high: a Friday
or a Monday holds fewer moved matches than it guessed, most of all in E2.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -5.1% | Price-matched random bets: -9.5% (p = 0.132); the favourite at the average price: -5.5% |
| Mean closing line value | -3.1% | 33.6% of the 883 bets with a closing price beat it |
| Bankroll Sharpe ratio | -0.22 | -2.1% a year, against bills' +1.9% a year |
| Max drawdown | -64.1% | The cap is 50% |
| Deflated Sharpe ratio | 0.13 | Level 0.95, over 1 trial |

The harness reports the rows above (`backtests/football-tv-slot-underdogs.json`). The rows
below come from a script that replays the same rule on the same matches. It gives the same
1,509 bets and the same -5.1%. It also backs, at the best price, every other underdog of
the three divisions, for a comparison. The implied rate is the mean of the underdog's
probability from the mean odds.

| Matches | Bets | Underdog won | Implied | Return a bet |
| --- | --- | --- | --- | --- |
| Television slot, E0 | 550 | 21.5% | 22.6% | -7.9% |
| Television slot, E1 | 656 | 27.3% | 26.6% | +1.7% |
| Television slot, E2 | 303 | 22.8% | 26.0% | -14.9% |
| Television slot, 2000 to 2012 | 651 | 26.4% | 25.6% | +0.5% |
| Television slot, 2013 to 2026 | 858 | 22.6% | 24.5% | -9.4% |
| Television slot, all | 1,509 | 24.3% | 25.0% | -5.1% |
| Every other match, all | 36,910 | 24.8% | 25.5% | -4.8% |

**The thesis did not hold.** In a television slot the underdog won 24.3% of the time,
against 25.0% that its price gave. That is the same shortfall as in every other match
(24.8% against 25.5%), and the return a bet, -5.1%, is the same as the -4.8% of backing every
other underdog. So the bookmakers do not price the underdog of a televised match any longer
than the underdog of a Saturday match. The bets beat price-matched random bets by 4.4
points, but the p-value of 0.132 is not significant. The bets lost to the closing line by 3.1%: the price moved against the
underdog before kick-off, as the market corrected the soft books' early prices, not the
other way. E1 alone, and the years before 2013, were slightly above zero. Those are splits
found after the test and are not evidence: each would be a new trial, and the later half,
with 858 bets, lost 9.4% a bet.

**What the unit did without.** The data has no broadcast list and no kick-off time. A
Friday or a Monday with at most 2 matches of a division is a proxy for a televised match.
It also takes rearranged matches that were not shown, and it misses televised matches on a
Saturday evening or a Sunday, which are the most of them in E0. The rule bets at the best
pre-match price of football-data's files, which may not be on offer at kick-off.

**Datasets that would help.** One, recorded under `wanted` in the YAML: the list of
televised English league matches, with kick-off times. It would test the claim on the
matches that were shown, and not on a weekday proxy.

**The literature issues opened.** None. The thesis cites only pages already in
`docs/literature/`, and the unattended run read no new source.
