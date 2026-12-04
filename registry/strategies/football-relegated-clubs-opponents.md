# Back the opponents of clubs just relegated from the top division

Draw `draw-1204033358`: a revise draw for a daily strategy in the sports betting market, on `football-relegated-clubs`. This is a new trial in that unit's family. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates.

## In brief

- **Claim:** A club just relegated into a second division is overbet on its name, so its opponent's price is too long.
- **Rule:** Bet one unit at the best pre-match price on the club that was not relegated to win each match against a relegated club in E1, D2, I2 and SP2.
- **Result:** Sharpe -0.86 and -28.9% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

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

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 5,879 match dates, with 10,995 bets: the parent's matches, on the other side.

| Measure | This unit | The parent, `football-relegated-clubs` | Reference |
| --- | --- | --- | --- |
| Return per unit staked | -7.0% | -4.1% | Random bets: -7.2%; the favourite at the average price: -5.9% |
| Mean closing line value | -2.2% | -2.3% | — |
| Bets that beat the closing line | 38.0% | 38.0% | — |
| Bankroll Sharpe ratio | -0.86 | -0.69 | Cash: +1.9% a year, with no loss |
| Max drawdown | -100.0% | -99.3% | — |
| Deflated Sharpe ratio | 0.00 over 2 trials | 0.00 over 2 trials | Level 0.95 |

The thesis did not hold. Backing the opponents lost more than backing the relegated clubs, and about as much as a random bet. The mean closing line value is not the mirror of the parent's: it is -2.2%, almost the same as the parent's -2.3%.

The closing line value was the premise of this revision, and the premise was a misreading. The harness computes it as the odds taken times the closing probability of the outcome, with the closing book's margin removed, less 1 (`betting._settle_bet`). So it is the bet's expected return if the closing price is fair. It is not the change in the price from the pre-closing quote to the close. A value of about -2% on both sides of the same matches is the margin that the best pre-closing price still carries against a fair closing line. It does not show that the price moved toward either club. So the parent's result gives no sign that its relegated clubs were overbet, and this unit finds none either.

Against the fair closing line, both sides did worse than expected: the relegated clubs by about 2 points per unit staked (-4.1% against -2.3%), and their opponents by about 5 points (-7.0% against -2.2%). The rest went to draws, which neither unit bets. With about 11,000 bets at odds near 3, the standard error of a return per unit staked is about 1.3 points. So the gap between the two sides is at most a weak sign that the relegated clubs win a little more often than the close says. It is not an edge after the margin.

The drawdown of 100% comes from the number of bets, about 400 a season at 1% of the bankroll each, with a loss of 7% per unit staked.

## What the unit did without

- **A price move.** The claim is about the price moving between the pre-closing quote and the close. The harness does not report that move, and this unit does not measure it. A check that compares the best pre-closing price with the best closing price on the side backed would test the claim directly.
- **A measure of support.** As in the parent, relegation is a proxy for a big club. The parent's `wanted` entry, each club's home attendance by season, would serve this unit too.
- **A source of its own.** The claim rests on the parent's result, not on a paper, so the spec has no `source` and the run has no split at a source's date.

## Literature issues

None opened. The one paper cited, Forrest and Simmons (2008), has #1691.
