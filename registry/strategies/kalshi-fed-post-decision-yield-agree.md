# Follow a Fed meeting's repricing after a statement only when the 2-year yield agrees

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1227235646`: a revise draw for an hourly strategy in the prediction markets market. It revises `kalshi-fed-post-decision-follow`, and it is a new trial in that unit's family. This thesis was written before any test of the rule. The hourly horizon fits, because Kalshi's trades give the replay a price at each hour. The draw's note on Yahoo's hourly bars doesn't apply.

## In brief

- **Claim:** After an FOMC statement, a move in Kalshi's Fed markets that the 2-year yield confirms keeps going to the decision.
- **Rule:** Once that day's yield is public, buy the side of a 5c move that agrees with it in the next two meetings' threshold nearest 50c, with 10%, and hold it.
- **Result:** Sharpe -1.06 and -3.6% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 20.7%; rejected.

## The claim

After an FOMC statement, the price of a coming meeting's Kalshi market moves. When the 2-year Treasury yield moved the same way on the day of the statement, the move is news and not noise, and Kalshi's price hasn't taken in all of it. So the side of the move, bought after the yield is published and held to the decision, pays more than its cost with the fee, and more than bills.

## What failed in the unit that it revises

`kalshi-fed-post-decision-follow` bought the side of a 10c move in the first 24 hours and sold it five days later. It was rejected, with a Sharpe ratio of -0.78. Its write-up names four faults, and this rule changes one thing for each:

| What failed | What this rule does |
| --- | --- |
| Many first moves reversed: only 3 of 15 meetings gained | It follows a move only when the 2-year yield's change on the day of the statement has the same sign |
| It sold after five days, so it paid the taker's fee and the spread twice | It holds to the payout, which has no fee |
| 125 of 140 orders found no fill within the hour | An order rests for up to 24 hours |
| The price at the statement could be weeks old, so it chose markets far from the rate | The price before must be at most 72 hours old at the statement |

It also reads the next two meetings, not one, and a move of 5c, not 10c. The filter on the yield removes moves, and 15 positions were already too few to judge.

## The mechanism

- **The bond market reads the statement first.** The 2-year yield is close to the mean of the policy rate that traders expect over two years. Its traders are large and quick. A Kalshi move with no move in the yield is likely one trader's order. A Kalshi move that the yield confirms is a change in the expected path of the rate.
- **Kalshi's price moves too little.** Ottaviani and Sørensen (2015) show that a binary market's price underreacts to news when each trader can invest only a bounded amount. That is the claim of `kalshi-release-morning-follow`, which follows other releases and holds to the payout.
- **Who loses:** the traders who sell into the move because it looks large, and those who leave old quotes on the book.
- **Why it may fail.** The yield for the day of the statement is public only on the next day, and the rule reads it from 00:00 UTC after that, about 30 hours after the statement. By then Kalshi may have taken in all of the news. `kalshi-contract-efficiency.md` finds that momentum rules on Kalshi lose money. `kalshi-fed-bill-lead` and its revisions, which lean on bill yields, were all rejected.

## The sources

- **The research report on `KALSHI-FED`, section 8** (`docs/tickers/KALSHI-FED.md`, `data_through: 2026-12-14`), which gave the idea of the move after a decision. It read the full history, so the idea carries hindsight. It states no publication date, so the spec gives none.
- **Ottaviani and Sørensen (2015)**, on underreaction in binary markets (issue #1682).
- **Mitts and Ofir (2026)**, `docs/literature/informed-trading-prediction-markets.md`, and `docs/literature/kalshi-contract-efficiency.md`. Both argue against the claim.

**More hindsight.** I read two results before I chose this rule. The first is the parent's, on the same markets and the same statements. The second is `kalshi-release-morning-follow`, which held to the payout and earned +38% to +42% on the dollars that it staked in Fed markets. So the choice to hold to the payout is fitted in part to results on this same sample. That unit is in the family of `kalshi-momentum`, so this family's trial count is too low for the search behind this rule. A pass here must be read with those trials in mind.

## What the dependency graph says

The graph has no edge to or from `KALSHI-FED`, because the series has no price (section 4 of the report). This rule uses no edge.

## The rule

Each hour, for Kalshi's Fed decision markets (`KALSHI-FED`):

1. Let *s* be the time of the last FOMC statement at or before the decision. Act only less than `window` = 72 hours after *s*.
2. Take the change in the 2-year yield (FRED's `DGS2`) from the last day before the statement's day to the statement's day, as known at the decision. Act only when it is `yield_move` = 0.03 points or more either way. A rise gives yes, the side of a higher rate, and a fall gives no.
3. Take the next `meetings` = 2 meetings that close after the decision. For each one, the threshold in doubt is the market whose last trade by *s* is nearest 50c, among those whose last trade was at most `base` = 72 hours old at *s*. The market id breaks a tie.
4. Buy the side from step 2 when that market traded in the last `fresh` = 1 hour, and its yes price moved `move` = 5c or more since *s* in the same direction.
5. Buy only a side priced from `low` = 10c to `high` = 90c, with `stake` = 10% of the bankroll, as a taker who pays Kalshi's fee. The order rests for `rest` = 24 hours. Hold it to its payout.

Each value was set once, before the test. `base`, `move`, `low`, `high` and `fresh` are those of `kalshi-release-morning-follow`, and `stake` is the parent's.

## The result expected, and what refutes it

Expected: 20 to 40 positions, a side that wins more often than its cost by a few cents, and a return a year above bills'.

Refuted: a mean return on the dollars staked, after fees, at or below zero, a return a year at or below bills', or a `rejected` verdict. Fewer than 20 positions would leave the test too small to judge.

## The test

`uv run python scripts/backtest.py kalshi-fed-post-decision-yield-agree` replayed the rule on Kalshi's Fed decision markets from 4 July 2021 to 28 December 2026 (2,004 days), with the parameters above and no others. The rule is `open_familyoffice/strategies/kalshi/fed/kalshi_fed_post_decision_yield_agree.py`, and its tests are in `tests/test_kalshi_fed_post_decision_yield_agree.py`. It is the second trial of its family. The parent's record was rerun at its own run time. Only its deflated Sharpe ratio changed, from 0.034 to 0.028, and it is still rejected.

## The result

**Rejected.** The bankroll lost 3.6% a year while bills earned 3.7% a year: -18.3% in all, against +22.3%. Its Sharpe ratio was -1.06, its drawdown 20.7% and its mean gross exposure 1.6% (`backtests/kalshi-fed-post-decision-yield-agree.json`). These figures are net of costs and before UK tax. The deflated Sharpe ratio is 0.003 against the level of 0.95, over 2 trials, and StepM doesn't reject.

**The thesis did not hold.** Each refutation that it named came true. A separate replay of the same rule listed its positions, and its total return matches the record. It is not a trial.

| Side | Positions | Won | Mean cost with fee | Staked | Net |
| --- | --- | --- | --- | --- | --- |
| Yes | 13 | 8 | 61.6c | $24,363 | -$20,707 |
| No | 14 | 3 | 66.3c | $40,489 | -$14,956 |
| Both | 27 | 11 | 64.0c | $64,852 | -$35,663 |

- **The side won too rarely.** It won 41% of the time at a mean cost of 64c a contract, so it needed to win about 64% of the time.
- **It isn't one position.** Each year from 2022 to 2026 lost money. Of the 19 statements with a position, 9 gained. The three largest losses, after the statements of March 2023, July 2025 and November 2022, are 72% of the net loss. The other 24 positions also lost, by $9,874.
- **The yield did not separate news from noise.** After the March 2023 statement, the yield fell and Kalshi's price for May fell with it. The rule bought no on "above 5.00%" at 75c, and the Fed then raised the rate. After the July 2025 statement, both rose. The rule bought yes on "above 4.25%" in September at 24c, and the Fed then cut. In both cases, the decision went against the move that the two markets had shared.
- **The changes to the orders did what they were for.** Of 35 signals, 27 filled, against 15 of 17 for the parent. The money staked rose from $10,325 to $64,852, and the mean gross exposure passed the harness's least of 1%. So the parent's loss didn't come from its thin fills. Better fills made the loss larger.

**What it says about holding to the payout.** `kalshi-release-morning-follow` gained in the same Fed markets when it followed other releases and held to the payout. This rule also holds to the payout, and it lost. So the holding period alone doesn't explain that unit's gain over the parent. The two rules still differ in their news, in their wait and in their stake, and this test doesn't separate those.

The opposite rule, which sells into the move, would look good on this sample. That is a split found after the test, on 27 positions, so it is not a result.

**After the source.** The report's `data_through` is 14 December 2026. The 14 days after it are too short to judge, under the 36 needed.

## What it had to do without

- **An intraday yield.** The day's `DGS2` is known only from 00:00 UTC two days after its date, about 30 hours after the statement. Its change also holds the hours before the statement. A price of 2-year note futures each minute would give the move after the statement alone, within the hour.
- **Quotes.** The price at the statement and the price now are last trades. Kalshi's order book is not in the repo.
- **Even stakes.** 8 of the 27 positions cost $3,000 or more, and 19 cost less, because an order fills only at later taker trades on its side.
- **A long sample.** Kalshi's Fed markets start in 2021, so there are 27 positions, and no crisis window.

## Literature

Ottaviani and Sørensen (2015) is already issue #1682. The other sources are in the repo. So this unit opened no literature issue. The run was unattended and searched for no new source.
