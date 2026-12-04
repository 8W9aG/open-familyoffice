# Back the opponents of clubs just relegated from the top division

Draw `draw-1204033358`: a revise draw for a daily strategy in the sports betting market, on `football-relegated-clubs`. This is a new trial in that unit's family. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates.

## The claim

The opening price on a club just relegated into a second division is too short, because bettors back the big name. So back the other club, the one that was not relegated, to win each league match against a relegated club, one unit, at the best pre-match price among individual bookmakers. Over the Championship (E1), the 2. Bundesliga (D2), Serie B (I2) and the Segunda División (SP2), the return per unit staked is above 0.

## What failed in the unit revised

`football-relegated-clubs` backed the relegated club in the same matches, on the story of Forrest and Simmons (2008) that bookmakers offer generous odds on the better-supported club. It was rejected: -4.1% per unit staked over 10,995 bets, and less than 0 in every division, on both sides and in both periods. Its mean closing line value was -2.3%: the price on the relegated club lengthened between the pre-closing quote and the close. Only 38% of its bets beat the closing price. That is the sign of a price that opens too short. The write-up said that this fits the other story in its mechanism better: a fallen big club is overbet on its name, and the market corrects the price before kickoff.

This revision makes one change to test that story: it takes the other side of each bet.

## The mechanism

A club relegated from the top division keeps a large support and a known name. Casual bettors, and bettors who still rate it as a top-division club, back it. A bookmaker that sees this money shortens the relegated club's price and lengthens its opponent's to balance its book, or to take a larger margin from the sentimental side. Sharper money then pushes the prices back before kickoff, which is the negative closing line value of the parent. If so, the opponent's pre-closing price is too long, and the price shortens toward kickoff. The ones who lose to the rule are the bettors who back the fallen club on its name.

The parent's result does not prove this. It lost less on the relegated club (-4.1%) than a random bet (-7.2%), so the relegated side's price did not carry a large margin. The opponent's side then can carry the larger part of the bookmaker's margin, and backing it can lose more than the parent. The test decides.

## The sources

- `football-relegated-clubs`, this unit's parent, and its result above. It is the main evidence for the claim. It is not a published source, so the spec has no `source`, and no split at a source's date is made.
- Forrest, D. and Simmons, R. (2008), "Sentiment in the betting market on Spanish football", Applied Economics 40(1), 119 to 126. The parent rests on it. Its abstract says that supporters of the more popular team are "offered more favourable terms on their wagers": the opposite of this claim. Literature issue #1691 covers it.
- The sibling football units: the same best-price rule for the bet. Random bets lose about 7% per unit staked.

## The exact rule

- Tickers: the second divisions E1, D2, I2 and SP2, and their top divisions E0, D1, I1 and SP1, from football-data.co.uk, on pre-closing odds. The top divisions are read only to find the relegated clubs. No top-division match is forecast or bet.
- Relegated club: as in the parent. A club in this season's second division that played in the paired top division the season before (E0 for E1, D1 for D2, I1 for I2, SP1 for SP2). The rule reads only matches played before the date. A season whose season before has no top-division matches in the data is not bet.
- Bet: one unit, 1% of the bankroll, on the club that was not relegated to win, in each league match of the season against exactly one relegated club, at home and away, at the best price. A match between two relegated clubs, or between two clubs not relegated, is not bet. Draws are not bet.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the parent.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1, for each second-division match.
- Benchmark: cash.
- Parameters: `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, and a mean closing line value above 0, the mirror of the parent's -2.3%.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. A mean closing line value above 0 with a return at or below 0 would mean that the price moves the way the claim says but not by enough to pay the margin.
