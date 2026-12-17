## In brief

- **Claim:** The market prices a club just promoted from the tier below too short, so backing its opponent returns more than its cost.
- **Rule:** Bet one unit at the best pre-match price on the opponent of each newly promoted club, in every league match of the season, in twelve divisions.
- **Result:** Sharpe -1.04 and -42.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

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

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 6,245 periods, with 32,306 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.7% | Price-matched random bets: -9.0%; the favourite: -5.5% |
| Mean closing line value | -2.3% | 38.2% of the bets with a closing price beat it |
| Bankroll Sharpe ratio | -1.04 | Cash: +1.9% a year, with no loss |
| Return a year | -42.3% | Cash: +1.9% |
| Max drawdown | -100.0% | — |
| Deflated Sharpe ratio | 0.00 | Over the family's 2 trials |

A diagnostic outside the harness took the same 32,306 bets, with the same test of a promoted
club and the same best price. It found the same return per unit staked, -3.7% (standard
error 0.7%), and split it.

| Bets | Bets | Return per unit staked |
| --- | --- | --- |
| On the promoted club itself, same matches | 32,306 | -6.1% |
| On the opponent at home / away | 16,154 / 16,152 | -2.0% / -5.4% |
| D1 / E0 / E3 / D2 | 1,976 / 2,652 / 2,145 / 2,407 | +0.4% / -0.0% / -1.4% / -1.6% |
| SP1 / I1 / E2 / SP2 | 2,652 / 2,757 / 4,125 / 3,611 | -2.5% / -3.2% / -3.3% / -3.9% |
| E1 / P1 / G1 / I2 | 3,275 / 1,909 / 1,303 / 3,494 | -4.9% / -5.2% / -5.3% / -10.9% |
| To July 2012 / from July 2012 | 15,012 / 17,294 | -5.2% / -2.4% |

The report's own test of the idea, from July 2012 to May 2026:

| Bets, from July 2012 | Outside D2 | D2 |
| --- | --- | --- |
| On the opponent of a promoted club | -2.5% (16,164 bets, standard error 1.0%) | -0.6% (1,130, 3.7%) |
| On each side of every match between two clubs that stayed | -3.4% (76,192, 0.6%) | -1.1% (4,532, 2.2%) |

The thesis did not hold. The opponent of a promoted club lost 3.7% per unit staked. It lost
in eleven of twelve divisions, and the one above 0, D1, is +0.4% over 1,976 bets. The
claim needed a return above 0, so it is refuted.

The direction of the idea held, but too weakly to pay. A promoted club's price is too short:
backing it lost 6.1% per unit, and backing its opponent lost 3.7%, against a mean margin of
7.5% across both. Outside D2 from July 2012, the opponent's bets lost 0.9 points less than
bets on clubs that stayed, about one standard error. So by the report's own rule the idea is
not refuted, but the gap is within noise. It is far smaller than the 13.7% loss on promoted
clubs that the D2 report found at Pinnacle's close. In D2 itself, which is in sample, the
opponent's bets lost 0.6%.

Part of the loss is the price, not the club. The mean closing line value is -2.3%, as in the
sibling units on the best-price rule (-0.7% to -2.3%): it is the usual gap between the best
pre-closing price and the close, not a sign for one side. The opponent's bets lost less at
home (-2.0%) than away (-5.4%), the home advantage that the price already holds.

The `source` is the D2 report, with `sample_end: 2026-05-17`. The after-source window has 8
periods, too short to judge, so there is no out-of-sample check. The whole backtest is in
sample for the idea in D2, and the eleven other divisions are the report's own out-of-division
test.

The bankroll's drawdown of 100% comes from the number of bets, about 1,250 a season over
twelve divisions at 1% of the bankroll each, with a loss of 3.7% per unit staked.

## The family

With this trial, the family `football-promoted-away-start` has two trials, and both records
count 2. The parent's verdict did not change: it is still rejected, and its DSR fell from
0.41 to 0.01. The thesis above quotes the parent's summary line, +1.3% a year. The parent's
record on `main` already said +0.7% a year, with a Sharpe ratio of -0.04, before this trial.
Its summary line is older than its record, and this PR does not change it.

## What the unit did without

- **The third tier in Germany, Italy and Spain.** No division below D2, I2 or SP2 is
  registered. So the rule finds a promoted club there as one that played in neither the same
  division nor the one above. A club that changed its name between seasons also passes that
  test, and is bet against as if promoted.
- **Ligue 1.** It is not registered, so a club new to F2 can't be told as promoted or
  relegated, and F2 is not bet.
- **Pinnacle's close.** The report's figure is at Pinnacle's close. The rule bets the best
  pre-closing price, as the sibling units do, because Pinnacle's prices in the store stop in
  October 2025.
- **A measure of how strong the promoted club is.** The rule bets against every promoted
  club alike. The family's first trial wanted the promoted club's record in the tier below,
  which only E1, E2, E3, D2, I2 and SP2 give here.

## Datasets that would help

Recorded under `wanted` in the YAML: the third tiers of Germany, Italy and Spain, and each
club's squad value before the season.

## Literature issues

No new source. The thesis cites the D2 report and the review of Angelini and De Angelis,
both already in the repo. Deutscher, Frick and Ötting (2018), the family's source, has #1515.
