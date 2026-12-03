# Back promoted teams away from home in the first quarter of the season

Draw `draw-1203010111`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The quarterly horizon is the rule's clock: it bets only in the first quarter of each season, the first 9 league matches of a newly promoted team.

## In brief

- **Claim:** Bookmakers underrate newly promoted teams at the start of a season, so backing them away from home returns more than its cost.
- **Rule:** Bet one unit on a newly promoted team at the best pre-match price in each away match among its first 9 league matches of the season.
- **Result:** Sharpe +0.17 and +1.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 31%; rejected.

## The claim

At the start of a season, bookmakers underrate the teams that were just promoted. They price a promoted team from what it did in the lower division and from the record of past promoted teams, and they learn how strong it is only as its matches are played. So back a newly promoted team, one unit, at the best pre-match price among individual bookmakers, in each of its away matches among its first 9 league matches of the season. Over the Bundesliga (D1) and Serie A (I1), the return per unit staked is above 0.

## The mechanism

A promoted team changes its squad in the summer and plays opponents it did not meet the season before. Its strength in the new league is the least known of any team's when the season starts. Deutscher, Frick and Ötting (2018) find that the odds underrate promoted teams at the very start of a Bundesliga season, most of all in their away matches, and that the bookmakers correct this within the season. Winkelmann, Ötting and Deutscher (2020) find the same positive effect of betting on promoted teams away at the very start of the season in Germany, and say "the same result holds" for Italy. The ones who lose to the rule are the bettors who back the established home team against a promoted visitor, at a price that assumes the promoted team is weak.

## The sources

- Deutscher, C., Frick, B. and Ötting, M. (2018), "Betting market inefficiencies are short-lived in German professional football", Applied Economics 50(30), 3240 to 3246, doi:10.1080/00036846.2017.1418082. The page gives the date as 2018, so the publication is given as 2018. Its abstract says: "We analyse odds from German first division Bundesliga soccer for the seasons from 2002/03 to 2015/16", and that "betting on recently promoted team wins generates temporarily positive returns, especially for away games". Its sample end is the end of the 2015/16 season, so the split is at 2016. The full text is paywalled. Only the abstract was read, so its exact window of matchdays and its odds are not known here.
- Winkelmann, D., Ötting, M. and Deutscher, C. (2020), "Short and long-term biases in European football pre-game betting markets", Bielefeld University Working Papers in Economics and Management No. 06-2020, August 2020. With football-data.co.uk's average odds for the big five leagues from 2005/06 to 2018/19, it finds "significantly increased chances betting on recently promoted teams in their away games at the very beginning of the season in Germany", and says "the same result holds for the Italian Serie A". It also says that the effect occurs "in only three of the fourteen seasons" in Germany. It is a check of the main source, not the source of the dates.
- `football-favourites-best-price`, `football-midweek-away` and their siblings: the same best-price rule for the bet. They all lost; random bets lose about 6.7% per unit staked.

## The exact rule

- Tickers: D1 (Bundesliga) and I1 (Serie A) from football-data.co.uk, on pre-closing odds. D1 is registered in this PR.
- Promoted team: a team in this season's division that played no match in the same division the season before. The first season in the data has no season before, so it is not bet. The rule reads only matches played before the date.
- First quarter: the promoted team's first 9 league matches of the season, counted from the matches played before the date (34 rounds in the Bundesliga, 38 in Serie A, so 9 is about a quarter of each).
- Bet: one unit, 1% of the bankroll, on the promoted team to win, in each of its away matches within its first quarter, at the best price. A match between two promoted teams is not bet, as in Winkelmann et al. Home matches of promoted teams, draws, and all other matches are not bet.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the sibling units.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `matches: 9`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected, from the sources: a return per unit staked above 0 on the promoted teams' early away bets, before 2016 at least. A weaker result that still supports the mechanism: those bets lose less than the same teams' away bets later in the season.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2016 but not after it.

## The result

Rejected. Run on 2000-08-11 to 2026-05-24, 3,124 match dates, with 580 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +0.35% | Random bets: -7.3%; the favourite at the average price: -3.2% |
| Mean closing line value | -0.72% | 41.4% of 302 bets with a closing price beat it |
| Bankroll Sharpe ratio | +0.17 | Cash: +3.10 |
| Max drawdown | -31.5% | — |
| Deflated Sharpe ratio | 0.82 | Level 0.95 |
| Sharpe ratio to 2016 / after 2016 | +0.32 / -0.10 | Cash: +3.10 / +3.15 |

A diagnostic outside the harness took every match of a promoted team against an established team, with the same promoted-team test and the same best price. It found the return per unit staked of a bet on the promoted team, by its match number in the season, its side, the league and the period. Its first-9 away bets are the unit's 580 bets.

| Bet on the promoted team | First 9 matches | Later matches |
| --- | --- | --- |
| Away, both leagues | +0.4% (580) | -10.8% (1,685) |
| Away, to 2016 / after | +9.2% (381) / -16.5% (199) | -11.8% / -9.0% |
| Away, Bundesliga (D1) | +14.8% (259) | -7.7% (684) |
| Away, D1 to 2016 / after | +40.6% (174) / -38.1% (85) | — |
| Away, Serie A (I1) | -11.3% (321) | -12.9% (1,001) |
| Away, I1 to 2016 / after | -17.2% (207) / -0.5% (114) | — |
| Home, both leagues | -11.7% (562) | -9.4% (1,704) |

- **The source's finding replicates in its own sample.** In the Bundesliga to 2016, the promoted team's early away bets made +40.6% per unit staked over 174 bets. Their mean best price is 6.6, so one bet has a standard deviation of about 2.4 units, the standard error is about 18 points, and this is about 2.3 standard errors above 0.
- **It does not hold after the source.** In the Bundesliga after 2016, the same bets lost 38.1% over 85 bets. Over both leagues, the Sharpe ratio is +0.32 to 2016 and -0.10 after it.
- **It does not carry to Serie A.** Early away bets on promoted teams lost 11.3% in Serie A, about as much as their later away bets (-12.9%). Winkelmann et al. said the effect held for Italy too. At the best price on this sample, it did not.
- **The weak form holds.** Early away bets on promoted teams (+0.4%) did much better than their later away bets (-10.8%), in both periods. Bets on promoted teams at home did not show this (-11.7% against -9.4%). So the start of the season is where the odds were weakest, as the source said. But since 2016 the early bets have not covered the margin.
- Its closing line value is -0.72%: the market did not move toward the promoted away team before kickoff. Its forecast, the mean odds, scores worse than the closing odds, as for every rule that bets at the pre-closing price.
- **After the source's date** it does not hold: the Sharpe ratio is -0.10 after 2016 and +0.32 before.
- The thesis did not hold. The return per unit staked is above 0, but only just, and the deflated Sharpe ratio is 0.82, below 0.95. The gain is all from the Bundesliga before the source's sample end.

## What it did without

- **The source's rule.** The full text of Deutscher, Frick and Ötting (2018) is paywalled, and only its abstract was read. Its window of matchdays and its odds are not known. The first 9 matches and the best individual price are this rule's own choices, made before the test. No other value was run.
- **The promoted team's record.** The rule treats all promoted teams the same. Its last season in the second division (D2, I2) is not registered, so a champion promoted with many points can't be told apart from a team promoted through the play-offs.
- **The summer's transfers.** A promoted team's squad changes in the summer. No transfer or squad-value data is registered.
- **A short sample after the source.** In the Bundesliga, 85 bets after 2016 have a standard error of about 26 points, so the loss after 2016 is about 1.5 standard errors from 0. It can't tell a market that learned from one that was never inefficient.

## Literature issues

- Issue #1515: Deutscher, Frick and Ötting (2018), the source.
- Issue #1516: Winkelmann, Ötting and Deutscher (2020), the check across the big five leagues.
