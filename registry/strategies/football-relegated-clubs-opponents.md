# Back the opponents of clubs just relegated from the top division

Draw `draw-1210000556`: a revise draw for a daily strategy in the sports betting market, on `football-relegated-clubs`. This thesis was written before any test. It is a new trial in the family `football-relegated-clubs`, and it does not replace that unit, whose result stays published.

## In brief

- **Claim:** A club just relegated from the top division is overbet on its name, so its second-division opponent's price is too long.
- **Rule:** Bet one unit at the best pre-match price on the club that was not relegated, in each match against a club just relegated, in E1, D2, I2 and SP2.
- **Result:** Sharpe -0.86 and -28.9% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

## The claim

A club just relegated from the top division is overbet on its name in its first season in the second division, so its price is too short and its opponent's price is too long. So back the opponent: the club that was not relegated, one unit, at the best pre-match price among individual bookmakers, in each league match of a relegated club against a club that was not relegated. Over the Championship (E1), the 2. Bundesliga (D2), Serie B (I2) and the Segunda División (SP2), the return per unit staked is above 0.

This is a revision of `football-relegated-clubs`, and a new trial in its family. That unit backed the relegated club in the same matches.

## The mechanism

`football-relegated-clubs` tested the story of Forrest and Simmons (2008): a bookmaker shades the price of a club with many supporters up, to win their bets. That unit was rejected. Backing the relegated club lost 4.1% per unit staked. Its mean closing line value was -2.3%, and only 38.0% of its bets beat the closing price. So the price on the relegated club lengthened toward kickoff, in every division, on both sides and in both periods. That is the other story that the unit's mechanism named: a fallen big club is overbet on its name, and the market corrects its price before kickoff.

If the pre-closing price on the relegated club is too short, the price on its opponent is too long at the same time. The opponent is the smaller club, and most bettors don't support it. The ones who lose to this rule are the bettors who back the fallen big club on its name at the short price, and the bookmakers who take the opponent's side at a price that the closing market makes shorter.

The case against it: the relegated club's bets lost less than a random bet (-4.1% against -7.2%). So the relegated club's price did not carry more of the margin than an average price. The opponent is usually the underdog, and the favourite-longshot bias makes an underdog's bet lose more than a favourite's. The closing line value can be above 0 while the return stays below 0.

## The sources

- `football-relegated-clubs` (this repo): the parent unit, rejected. Its record and its diagnostic give the closing line value of -2.3% and the returns by side, division and period. This revision was chosen after that result was known, so the parent's whole sample, 2000-08-11 to 2026-05-31, is in sample for the idea. It is counted as a second trial of the family.
- Forrest, D. and Simmons, R. (2008), "Sentiment in the betting market on Spanish football", Applied Economics 40(1), 119 to 126, doi:10.1080/00036840701522895. This is the parent's source. This unit tests the opposite sign of the effect that the source found, so the spec doesn't set `source`. The source's sample end is not known.
- The sibling football units: the same best-price rule for the bet. Random bets lose about 7% per unit staked.
- The dependency graph (#2437): it says nothing here. Its build of 2026-12-08 has 282 members, and none of E1, D2, I2, SP2, E0, D1, I1 or SP1 is among them. None of them has a ticker report in `docs/tickers/`. So the thesis uses no edge. This line was added after the test, when `main` added the step to the skill. It changes nothing in the rule.

## The exact rule

- Tickers: the second divisions E1, D2, I2 and SP2, and their top divisions E0, D1, I1 and SP1, from football-data.co.uk, on pre-closing odds. The top divisions are read only to find the relegated clubs. No top-division match is forecast or bet.
- Relegated club: a club in this season's second division that played in the paired top division the season before (E0 for E1, D1 for D2, I1 for I2, SP1 for SP2), the same test as the parent's. The rule reads only matches played before the date.
- Bet: one unit, 1% of the bankroll, on the club that was not relegated to win, in each league match between a relegated club and a club that was not relegated, at home and away, at the best price. A match between two relegated clubs is not bet. Draws, the relegated club, and all other matches are not bet. So the matches are exactly the parent's 10,995 bets, and only the side changes.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the parent.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1, for each second-division match, as in the parent.
- Benchmark: cash.
- Parameters: `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected: a mean closing line value above 0, as the price on the opponent shortens toward kickoff, and a return per unit staked above 0.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. If the closing line value is above 0 but the return is below 0, the price moves as the claim says but the move is smaller than the margin, and the rule is rejected.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 5,879 match dates, with 10,995 bets: the same matches as the parent, on the other side.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -7.0% | The parent, on the relegated club: -4.1%; price-matched random bets: -8.7%; the favourite: -6.8% |
| Mean closing line value | -2.2% | 38.0% of the bets with a closing price beat it; the parent: -2.3% and 38.0% |
| Bankroll Sharpe ratio | -0.86 | Cash: +1.9% a year, with no loss |
| Max drawdown | -100.0% | — |
| Deflated Sharpe ratio | 0.00 | Level 0.95, over 2 trials |

A diagnostic outside the harness took the same 10,995 bets, with the same relegated-club test and the same best price. It found the same return per unit staked, -7.0%, and split it by side, division and period.

| Bets on the opponent | Bets | Return per unit staked |
| --- | --- | --- |
| At home | 5,495 | -4.2% |
| Away | 5,500 | -9.9% |
| E1 / D2 / I2 / SP2 | 3,276 / 1,975 / 2,801 / 2,943 | -5.0% / -6.6% / -11.0% / -5.8% |
| To 2008 / after 2008 | 3,756 / 7,239 | -11.0% / -5.0% |

The thesis did not hold. Backing the opponent lost 7.0% per unit staked, more than backing the relegated club (-4.1%). It lost in every division, on both sides and in both periods. So the market does not price the fallen big club too short. If there is a bias, it is small, and it is toward the relegated club being priced slightly long, which is what the parent unit's source said. But the parent's loss shows it is smaller than the margin.

The closing line value did not separate the two sides. The parent's bets had a mean closing line value of -2.3%, and this unit's bets on the other side of the same matches have -2.2%. So the parent's -2.3% was not a sign that the price on the relegated club was too short. It is the usual distance between the best pre-closing price and the closing price in these files: other units with the same best-price rule show -0.7% to -2.3%, such as `football-away-favourites` at -2.2%. The mechanism of this revision read that number as a signal for one side, and the test shows it was not.

The rule has no `source`, so there is no "after the source" check. The idea came from the parent's result on the whole sample, so the whole sample is in sample for it.

The bankroll's drawdown of 100% comes from the number of bets, about 400 a season at 1% of the bankroll each, with a loss of 7% per unit staked.

## The family

With this revision, the family `football-relegated-clubs` has two trials, and both records count 2. The parent's verdict did not change: it is still rejected, with a DSR of 0.00.

## What the unit did without

- **A measure of support.** As in the parent, relegation is the proxy for a big club with many supporters. A direct measure, such as mean home attendance, would let a rule bet for or against the better-supported club in any match.
- **Ligue 2.** Ligue 1 is not registered, so F2's relegated clubs can't be found.
- **A side-neutral closing line value.** The harness's closing line value includes the usual gap between the best pre-closing price and the closing price. A thesis that reads it as a signal for one side should first compare it with the other side of the same matches.

## Datasets that would help

Recorded under `wanted` in the YAML: each club's mean home attendance in each season.

## Literature issues

No new source. The parent's source, Forrest and Simmons (2008), has #1691.
