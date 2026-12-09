# Back the home team whose own home advantage is large

Draw `draw-1209171919`: an explore draw for a weekly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: a team plays about one home match and one away match each fortnight, and the rule reads how each team's home and away records change from week to week.

## In brief

- **Claim:** A team whose home record beats its away record by much more than usual wins at home more often than its odds say.
- **Rule:** Bet one unit at the best pre-match price on a home team whose last 19 home matches gave at least 1.0 more points per match than its last 19 away matches.
- **Result:** Sharpe -0.71 and -19.4% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 99.7%; rejected.

## The claim

Some teams gain more from playing at home than others. When a team's points per home match have been at least 1.0 more than its points per away match over its last 19 home and 19 away league matches, it wins at home more often than its odds say. So back that team at home, one unit, at the best pre-match price among individual bookmakers. Over the twelve registered divisions, the return per unit staked is above 0.

## The mechanism

The odds price a home advantage, but a bookmaker's model and most bettors' views start from a team's overall strength and add a home advantage that is about the same for each team in a division. If a team's own home advantage is larger than the division's, because of its ground, its crowd, the distance that visitors travel or a style of play that suits its own pitch, the odds give that team too little at home. The ones who lose to the rule are the bettors who back the visitors, or the draw, at a price set from the visitors' overall strength.

The counter-claim is strong. A team's home and away records over 19 matches each are noisy: the standard error of the difference in points per match is about 0.4. So most of a gap of 1.0 against a division's mean of about 0.4 can be luck, and luck does not persist. Bookmakers also have each team's home and away records, and they may already price a persistent part.

## The sources

- Clarke, S. R. and Norman, J. M. (1995), "Home ground advantage of individual clubs in English soccer", The Statistician 44(4), 509 and after, doi:10.2307/2348899. Crossref gives no retraction. It is the classic study of the home advantage of each club, and the reason to ask whether the advantage differs between clubs. Its text could not be read here (JSTOR refused the fetch, and the open copy returned 403), so this thesis does not state its findings, its sample end or its publication date. It supports the question only. The spec gives no `source`, and the backtest is not split at a date.
- Fischer and Haucap (2022), in literature issue #1476, and Winkelmann, Deutscher and Ötting (2021), in literature issue #1565: the odds were slow to price the loss of the home advantage in the ghost games. They suggest that the market can misprice the home advantage. `football-ghost-games-away` tested that case.
- `football-midweek-away`: the same best-price rule for the bet. Its diagnostic found that every side at the best price loses about 2% to 5% per unit staked, so the rule must beat that cost.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds.
- A team's record: its last `window: 19` home league matches and its last 19 away league matches before the match date, in any of the twelve divisions and any season. A team is known by its name in the files.
- A team's home advantage: its points per home match minus its points per away match over that record, with 3 points for a win and 1 for a draw. A team with fewer than 19 home or 19 away matches has none, and is not bet.
- Bet: when the home team's home advantage is at least `min_advantage: 1.0`, one unit, 1% of the bankroll, on the home team to win, at its best price. The draw and the away team are not bet. The away team's record is not read.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`).
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 19`, `min_advantage: 1.0`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 on the home team, and a mean closing line value above 0.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened, but not refuted, if the bets lose less than other home teams at the best price, which a diagnostic outside the harness will measure.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 6,312 match dates, with 15,200 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.3% | Random bets: -8.9%; the favourite at the average price: -5.7% |
| Mean closing line value | -1.8% | 39.5% of bets beat the closing line |
| Bankroll Sharpe ratio | -0.71 | -19.4% a year, against bills' +1.9% a year |
| Max drawdown | -99.7% | — |
| Deflated Sharpe ratio | 0.00 | Level 0.95, over 1 trial |
| Mean gross exposure | 2.4% | — |

The claim is refuted: the return per unit staked is below 0, and the bets lost on the closing line, so the market did not learn of a team's home advantage late. The weak form fails too. A diagnostic outside the harness took every home team with a full record, at its best price, and put it in a bucket by its home advantage. Its count of bets with an advantage of at least 1.0 is the unit's, 15,200, and their return is the unit's.

| The home team's home advantage | Matches | Return per unit staked |
| --- | --- | --- |
| Below 0 | 13,001 | -3.4% |
| 0 to 0.5 | 47,515 | -3.7% |
| 0.5 to 1.0 | 45,622 | -2.3% |
| 1.0 or more (the rule) | 15,200 | -3.3% |
| All | 121,338 | -3.1% |

The return does not rise with the home advantage. The home teams that the rule backs lost a little more than every home team at the best price. So the odds price a team's past home and away records, or the gap between them is mostly luck, as the counter-claim said. The return of the bucket from 0.5 to 1.0 is the highest, but it was not the rule, and choosing it now would fit the rule to the test.

## What the unit did without

- A team's record counts only league matches in the twelve divisions. A team that moves into an unregistered division (such as a National League club, or a club relegated from F2) loses those matches, and its record restarts when it returns.
- A team is known by its name in the files. A club that football-data renamed starts a new record.
- The cause of a team's home advantage (the distance that visitors travel, the ground, the crowd) is not measured. The rule reads only the gap in points, which mixes a lasting cause with luck. The `wanted` entry asks for the distance.

## Literature issues

- Issue #2407: Clarke and Norman (1995), the source of the question. Its text could not be read here.
- Issues #1476 (Fischer and Haucap) and #1565 (Winkelmann, Deutscher and Ötting) were already open.
