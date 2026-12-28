# Follow a Fed meeting's repricing after a statement only when the 2-year yield agrees

Draw `draw-1227235646`: a revise draw for an hourly strategy in the prediction markets market. It revises `kalshi-fed-post-decision-follow`, and it is a new trial in that unit's family. This thesis was written before any test of the rule. The hourly horizon fits, because Kalshi's trades give the replay a price at each hour. The draw's note on Yahoo's hourly bars doesn't apply.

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
