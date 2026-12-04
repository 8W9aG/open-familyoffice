# Back clubs just relegated from the top division, in their second-division matches

Draw `draw-1203131935`: an explore draw for a daily strategy in the sports betting market. The draw suggested the second divisions D2, F2, G1, SP2 and I2. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates.

## In brief

- **Claim:** Bookmakers offer generous odds on well-supported clubs, so clubs just relegated into a second division are priced too long.
- **Rule:** Bet one unit at the best pre-match price on a club just relegated from the top division to win each of its second-division league matches in E1, D2, I2 and SP2.
- **Result:** Sharpe -0.69 and -17.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 99%; rejected.

## The claim

Bookmakers offer generous odds on clubs with many supporters. In a second division, the clubs with the most supporters are mostly the clubs that were just relegated from the top division. So back a club in its first season back in the second division, one unit, at the best pre-match price among individual bookmakers, in each of its league matches against a club that was not relegated. Over the Championship (E1), the 2. Bundesliga (D2), Serie B (I2) and the Segunda División (SP2), the return per unit staked is above 0.

## The mechanism

Forrest and Simmons (2008) find that in Spain's top division "odds appear to be influenced by the relative number of fans of each club in a match, with supporters of the more popular team offered more favourable terms on their wagers". A bookmaker competes for the many bettors who support a big club, so it shades their club's price up. A club relegated from the top flight brings its large support down with it, and it is often the best-supported club in its new division for a season or more. If bookmakers price its matches to draw its supporters' bets, the price on it to win is too long. The ones who lose to the rule are the bookmakers, who give up margin to win a big club's supporters, and the bettors who back the smaller opponent at the shortened price.

The opposite story is also possible: a fallen big club is overbet on its name, and its price is too short. The test does not choose between them in advance. It measures the return of backing the relegated club, and a return below 0 counts against the claim.

## The sources

- Forrest, D. and Simmons, R. (2008), "Sentiment in the betting market on Spanish football", Applied Economics 40(1), 119 to 126, doi:10.1080/00036840701522895. Its abstract says: "We employ a sample of over 3000 bets available on matches from the top tier of Spanish football", and that "supporters of the more popular team [are] offered more favourable terms on their wagers". It reports "similar findings for a sample of games from Scotland". Only the abstract was read: the full text could not be extracted. So its measure of popularity, the size of the effect and its sample end are not known here. The record gives the publication as 2008, so the split is at 2008. The sample end is not given.
- `football-promoted-away-start`: the mirror case, promoted teams in the top division, was rejected (+0.35% per unit staked, all of it before 2016).
- The sibling football units: the same best-price rule for the bet. Random bets lose about 7% per unit staked.

## The exact rule

- Tickers: the second divisions E1, D2, I2 and SP2, and their top divisions E0, D1, I1 and SP1, from football-data.co.uk, on pre-closing odds. The top divisions are read only to find the relegated clubs. No top-division match is forecast or bet. F2 is left out because Ligue 1 is not registered, so its relegated clubs can't be found. G1 is a top division.
- Relegated club: a club in this season's second division that played in the paired top division the season before (E0 for E1, D1 for D2, I1 for I2, SP1 for SP2). The rule reads only matches played before the date. A season whose season before has no top-division matches in the data is not bet.
- Bet: one unit, 1% of the bankroll, on the relegated club to win, in each of its league matches of the season, at home and away, at the best price. A match between two relegated clubs is not bet. Draws, the opponents, and all other matches are not bet.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the sibling units.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1, for each second-division match.
- Benchmark: cash.
- Parameters: `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, and a mean closing line value above 0, as the bookmakers' generous opening price on the big club shortens toward kickoff.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2008 but not after it.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 5,879 match dates, with 10,995 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -4.1% | Random bets: -7.2%; the favourite at the average price: -5.9% |
| Mean closing line value | -2.3% | 38.0% of the bets with a closing price beat it |
| Bankroll Sharpe ratio | -0.69 | Cash: +1.9% a year, with no loss |
| Max drawdown | -99.3% | — |
| Deflated Sharpe ratio | 0.00 | Level 0.95 |
| Sharpe ratio to 2008 / after 2008 | -0.74 / -0.57 | Cash: +6.63 / +3.69 |

A diagnostic outside the harness took the same 10,995 bets, with the same relegated-club test and the same best price. It found the return per unit staked by side, division and period.

| Bets on the relegated club | Bets | Return per unit staked |
| --- | --- | --- |
| At home | 5,500 | -2.6% |
| Away | 5,495 | -5.7% |
| E1 / D2 / I2 / SP2 | 3,276 / 1,975 / 2,801 / 2,943 | -3.5% / -4.3% / -5.0% / -3.9% |
| To 2008 / after 2008 | 3,756 / 7,239 | -4.8% / -3.8% |

The thesis did not hold. Backing relegated clubs loses less than a random bet (-4.1% against -7.2%) and less than the favourite (-5.9%), so their prices carry a smaller margin than the average price. But the loss is still larger than zero in every division, on both sides and in both periods. The mean closing line value is -2.3%: the price on the relegated club lengthens toward kickoff. That is the opposite of the expected sign. It fits the other story in the mechanism better: the opening price on a fallen big club is too short, and the market corrects it before kickoff. The edge did not hold after the source's date either, but it did not hold before it.

The bankroll's drawdown of 99% comes from the number of bets, about 400 a season at 1% of the bankroll each, with a loss of 4% per unit staked.

## Note, 2026-12-04

The result above reads the mean closing line value of -2.3% as a price that lengthened toward kickoff. That reading is wrong. The harness computes the closing line value as the odds taken times the closing probability with the margin removed, less 1, so it is the bet's expected return at the closing line, not a price move. The revision `football-relegated-clubs-opponents` backed the other side of the same matches and also had a mean closing line value of -2.2%, with a return of -7.0% per unit staked. So the value is the margin that the best pre-closing price carries on either side. It is no evidence for the story that a fallen big club is overbet. The verdict does not change.

## What the unit did without

- **A measure of support.** Forrest and Simmons measure each club's number of fans. This unit uses relegation as a proxy: a relegated club is usually larger than the rest of its second division, but not always, and a big club that stays in the second division for more than one season is not bet.
- **Ligue 2.** F2 was suggested by the draw, but Ligue 1 is not registered, so F2's relegated clubs can't be found.
- **The source's full text.** Only its abstract could be read, so the unit does not know the size of the effect that the paper found, or its sample end.

## Datasets that would help

Recorded under `wanted` in the YAML: each club's mean home attendance in each season, which measures support directly and lets the rule back the better-supported club in any match.

## Literature issues

- Forrest and Simmons (2008), "Sentiment in the betting market on Spanish football": #1691.
