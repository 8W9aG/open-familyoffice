## The claim

The market overrates a club just promoted from the tier below in its first season up. So
its opponent's price is too long. Back the opponent of each newly promoted club to win, one
unit, at the best pre-match price among the individual bookmakers, in each league match of
the season, home and away. Over the twelve divisions where a promoted club can be found,
the return per unit staked is above 0.

This is a trial in the family of `football-promoted-away-start`, as the D2 report asks
(section 8). That unit backed promoted clubs away from home early in the season, and the
project rejected it. This unit takes the other side, and bets for the whole season.

## The mechanism

A promoted club arrives with a record earned against weaker clubs. Its points, its goals
and its name from the tier below say little about how it will do against the clubs of the
new division. Bettors and bookmakers who read last season's form, or who back the club on
the story of its rise, price it too short. Its opponents are mostly established clubs of
the division, whose prices are then too long. The ones who lose to this rule are the
bettors who back the promoted club on its rise, and the bookmakers who shade its price
toward them.

The case against it. `football-promoted-away-start` found the opposite in its sample.
Deutscher, Frick and Ötting (2018) find the odds underrate promoted clubs early in a
Bundesliga season, and the parent backed them. It lost little: +1.3% a year against
bills' +1.9%. So the promoted club's price may be close to fair. A bet on its opponent
then pays the margin, and the best-price rule's bets lose about 7% per unit staked in
the sibling units. The opponent is the favourite more often than not, and the
favourite–longshot bias makes a favourite's bet lose less than an average bet. That
helps this rule, but it does not make it win.

## The sources

- **The D2 report** (`docs/tickers/D2.md`, sections 4 and 8, `data_through: 2026-05-17`).
  At Pinnacle's close from 2012/13 to July 2025, D2 clubs new from the third tier won
  27.6% of their matches against 31.4% priced. A bet on them lost 13.7% per unit staked
  over 1,190 bets, with a standard error of 4.4%. Clubs that stayed in D2 lost 1.8% a bet.
  The idea was found in the full history of D2 up to `data_through`. So it carries
  hindsight, and the spec sets `source` with `sample_end: 2026-05-17`. The whole backtest
  is then before the source's date, and the after-source check has no window. The report
  states no publication day apart from its data date, so the spec gives none.
- **Angelini and De Angelis**
  ([review](../../docs/literature/football-betting-efficiency.md)): the mean odds in the
  European leagues are efficient in most leagues, with exploitable biases in a few. That
  is the prior this rule must beat.
- **`football-promoted-away-start`** (this repo, rejected): the family's first trial, with
  the same test of a new club in a top division.
- **`football-relegated-clubs-opponents`** (this repo, rejected): the same shape of bet,
  on the opponent of a club that changed division, from the other direction. It lost 7.0%
  per unit staked.

The D2 figure is in sample for this idea, so D2 is reported apart from the other eleven
divisions. The report's own test of the idea is outside D2.

## What the dependency graph says

Nothing. The graph `registry/graphs/all.json` has no member among E0, E1, E2, E3, D1, D2,
I1, I2, SP1, SP2, G1 or P1. The D2 report's section 4 says the graph has no edge into or
out of D2: the graph reads daily series, and a match table is not one. The reports on D1,
E3, I1 and SP1 say the same. So the thesis uses no edge.

## The exact rule

- **Tickers:** E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, G1 and P1, from football-data.co.uk,
  on pre-closing odds. F2 is not bet: Ligue 1 is not registered, so a club new to F2 may
  have come down from Ligue 1 or up from the third tier.
- **Division above:** E1 for E2, E2 for E3, E0 for E1, D1 for D2, I1 for I2 and SP1 for
  SP2. E0, D1, I1, SP1, G1 and P1 are top divisions and have none.
- **Newly promoted club:** a club in this season's division that played no match in the
  same division the season before, and no match in the division above the season before.
  So a club relegated from above is not a promoted club. The test needs matches of the
  division in the season before, and of the division above in the season before when there
  is one. Without them, no club of that division's season is promoted. The rule reads only
  matches played before the date.
- **Bet:** one unit, 1% of the bankroll, on the other club to win, in each league match
  between a newly promoted club and a club that is not newly promoted, at home and away,
  in every round of the season. A match between two newly promoted clubs is not bet.
  Draws, the promoted club and all other matches are not bet.
- **Best price:** the highest odds among the individual bookmakers in the file, not the
  `Avg` or `Max` summaries and not the Betfair exchange, as in the family.
- **Forecast for the scoring checks:** the mean odds across the same bookmakers, as
  probabilities scaled to sum to 1, for each match of the twelve divisions.
- **Benchmark:** cash. **Horizon:** monthly, as drawn.
- **Parameters:** `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 over all twelve divisions. Outside D2, from
2012/13 to 2025/26, a return per unit staked above that of a bet on each side of every
match between two clubs that stayed in their division, at the same best price.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe
ratio is below the harness's level. The report's own form of the idea is refuted if, outside
D2 from 2012/13 to 2025/26, the bets on promoted clubs' opponents return no more than those
bets on clubs that stayed.
