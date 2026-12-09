# Back the home team whose own home advantage is large

Draw `draw-1209171919`: an explore draw for a weekly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: a team plays about one home match and one away match each fortnight, and the rule reads how each team's home and away records change from week to week.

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
