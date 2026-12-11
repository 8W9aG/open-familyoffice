# Back every draw in the eleven divisions other than the Bundesliga

Draw `draw-1211021720`: an explore draw for a monthly strategy in the sports betting market. Its suggestions put first the divisions F2, D2, I2, SP2 and D1, the dataset football-data, and three ideas from D1's research report. The first idea is built in `football-low-home-share-away`. This unit builds the second one, "Draws at Pinnacle's close". This thesis was written before any test. A betting strategy is replayed match by match, on match dates; the rule has no state, and its horizon label is monthly.

## In brief

- **Claim:** The draw is priced too long in every division, not only in the Bundesliga, so backing it returns more than its cost.
- **Rule:** Bet one unit at the best individual pre-match price on the draw of every match in the eleven registered divisions other than D1.
- **Result:** Sharpe -1.80 and -91.8% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

## The claim

In D1's research report, one unit on every Bundesliga draw at Pinnacle's closing price returned +0.8% a bet from August 2012 to May 2025. The home win returned −1.0% and the away win −4.5%, so the draw was the only one of the three outcomes above zero. If the draw is priced too long in general, and not only in one league, then one unit on the draw of every match in the other eleven registered divisions (E0 to E3, D2, I1, I2, SP1, SP2, F2 and G1), at the best pre-match price among the individual bookmakers, returns more than 0 a unit staked.

## The mechanism

Bettors like to back a team to win, and few back a draw. A bookmaker who balances its book, or who prices to the flow of money, then makes the two win prices short and lets the draw drift. The bettors who lose to the rule are the ones who back the teams at those short prices.

The counter-claim is strong. The +0.8% a bet is one number from one division, from about 4,000 matches. A draw at odds near 3.5 has a standard error of about 2.7% a bet over 4,000 bets, so +0.8% is well inside noise. The report counts it as a description of the history, not an edge. Pinnacle's close is not a price that the harness can bet: the rule must take a pre-match price, and the pre-match margin is larger. The best individual price takes back some of that margin. In this registry, `football-close-match-draws` (the draw when the two teams are close, Sharpe −0.05) and `football-low-scoring-draws` (the draw between two low-scoring teams, −0.20) both lost.

## The sources

- D1's research report, `docs/tickers/D1.md`, section 4 ("Flat bets at Pinnacle's close") and section 8, the second idea ("Draws at Pinnacle's close"), with `data_through: 2026-05-16`. The report read the full history up to that day, so the idea carries hindsight: it is counted as a trial, and the spec's `source` sets `sample_end: 2026-05-16`. This unit removes D1 from the test, so the eleven divisions are out of sample for the idea over all their years. The span after the source date is the few match dates to the data's end.
- The report cites issue #1590 for the flat-bet figures. No paper is the main source.
- `football-close-match-draws` and `football-low-scoring-draws`, in this registry.

## What the dependency graph says

D1's report, section 4: `registry/graphs/all.json` has no edge into or out of D1. The graph reads daily series, and a match table is not one. The same holds for the other eleven divisions. So this thesis uses no edge, and it agrees or disagrees with none.

## The exact rule

- Tickers: E0, E1, E2, E3, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds. D1 is left out, because the idea was found in it.
- Bet: one unit on the draw of every match that has all three prices from at least one individual bookmaker. Home and away wins are never bet.
- Price: the best draw price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities of the same bookmakers, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `unit_stake: 0.01`. The rule has no other parameter. It is run once.

## The result expected, and what refutes it

Expected: a return per unit staked from −3% to +1%. The best individual price has a margin near 2% to 4% on the draw, and the draw bias, if it is there, is smaller than that.

Refuted if the return per unit staked over all bets is not above 0, which is the report's own test ("draws in the other divisions lose more than the margin" is a weaker form). Also refuted if the closing line value is not above 0: a draw that is too long should shorten before kick-off. A positive return with a negative closing line value would be luck, not a price that is wrong.

## The test

`uv run python scripts/backtest.py football-draws-other-divisions`, run once with the parameters above. The record is `backtests/football-draws-other-divisions.json`.

- **Verdict:** rejected. From August 2000 to May 2026 (6,300 match dates), the bankroll returned −91.8% a year with a Sharpe of −1.80, and it lost all of it (drawdown 100%). Bills returned +1.9% a year.
- **Bets:** 117,723 draw bets, one on each match with prices.
- **Return per unit staked:** −4.21%. A price-matched random bet returned −9.03%, and a bet on the favourite −5.68%. So the draw lost less than a random bet at the same prices, but it lost much more than 0. The mean margin it paid was 7.55%.
- **Closing line value:** −2.34%, and only 30.3% of bets beat the close. The draw price lengthened before kick-off more often than it shortened, so the market did not move toward the rule's view.
- **Scores:** the mean-odds forecast's log score (1.0159) and Brier score (0.6090) are worse than the close's (1.0116 and 0.6062). The forecast is the market's, not the rule's, so this only says that the pre-closing odds are less accurate than the closing odds.
- **After the source:** only 9 match dates follow D1's report (16 May 2026), too few to judge. The store ends on 31 May 2026.
- **By division** (a description after the test, from the same bets; not a trial): the return per unit staked was below 0 in each of the eleven divisions over the full span, from −0.20% (I2) to −7.01% (SP1). From August 2012, the span of the report's figure, the eleven divisions together returned about −2.1% a unit over 63,882 bets. Only D2 (+1.65%) and I2 (+5.82%) were above zero. D1 itself, left out of the test, returned +1.94% a unit at the best price from August 2012, and −4.12% over its full span. So the report's figure is a late span of one division, and the earlier years of the same division lose.

## Did the thesis hold?

No. The return per unit staked is −4.2%, below 0, and the closing line value is −2.3%, below 0, so both refutation tests hold. The draws lost less than the margin paid on them (7.5%), so the draw may be a little long against the other two outcomes, but not by enough to beat the price. The report's +0.8% a bet in D1 does not carry to the other divisions.

## What the unit had to do without

- Pinnacle's closing price cannot be bet: the harness bets only a pre-match price, so the test is at the best individual pre-match price, as the report's idea asks. Its margin is larger than the close's.
- The bets are flat at 1% of the bankroll on every match, with many matches on one date, so a small loss a bet compounds to a total loss of the bankroll. The return per unit staked is the fair measure of the claim.
- The span after the source is 9 match dates.

## Literature issues

None. The idea's source is D1's research report in this repository, and the report's figure comes from issue #1590. No outside source was read: this was an unattended run, which does not search the web.
