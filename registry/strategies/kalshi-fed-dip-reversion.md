# Buy a Kalshi Fed-decision contract at its 20-day low, and sell it 5 days later

Draw `draw-1203110647`: an explore draw for a daily strategy in the prediction markets market. This thesis was written before any test. When it was drawn, the harness had no replay for event contracts (#1496), and the claim of `draw-1203105520` (PR #1660) builds that replay in its own PR. So this strategy waits for that replay to land, and is then tested on it. The thesis does not change to fit the replay.

## The claim

A Kalshi Fed-decision contract whose price falls to its lowest daily close in 20 days tends to rise back over the next 5 days. So buy it then, as a taker who pays the fee, and sell it 5 days later at a traded price. Over many meetings and outcomes, the return after Kalshi's fees is above the bill rate.

## The mechanism

Prediction-market prices move more than the news justifies (excess volatility, #944). Thin books let one large order push the price, and no arbitrageur with a large balance sheet pushes it back at once. A buyer at the low supplies liquidity to the trader who sold in a hurry, and earns the reversal. The losers are the impatient sellers. A Fed-decision market is open for months, and its outcome follows fed funds futures closely (#1405). So a fall that the futures do not share is more likely noise than news. This rule does not read the futures. It only bets that, on average, the dips revert.

## The sources

- Dujava (2026), "Exploiting mean-reversion in decentralized prediction markets: evidence from Polymarket binary contracts", Quantpedia, reviewed in `docs/literature/polymarket-mean-reversion.md`. The rule buys at the X-day rolling minimum and sells after Y days. Its data run to 1 January 2026, and it was published on 17 April 2026. At 0.1% a trade, only the slow variants keep a positive return. This rule fixes the slowest variant, X = 20 and Y = 5, in advance. The other 11 variants of the source's grid are not run.
- The source used three contracts, all of which paid out on the side it held. This test uses every market of the `KXFED` series, of each outcome and each meeting, including those that resolved against the side bought.
- `docs/literature/kalshi-makers-takers.md`: takers on Kalshi lose on average after fees. This rule is a taker, so the source predicts that fees can take the edge.

## The exact rule

- Series: Kalshi's `KXFED` (`KALSHI-FED`). Each market is one outcome of one FOMC meeting, such as "the upper bound is above 4.25% after the December meeting".
- Daily close: the last traded yes price of a market before 00:00 UTC each day. A day with no trade carries the last close forward.
- Decision: once a day at 00:00 UTC, for each market that is open, has at least `lookback` = 20 daily closes, and closes more than `hold` = 5 days later.
- Signal: buy yes when the newest daily close is at or below the minimum of the last `lookback` = 20 daily closes, and is from `low` = 0.10 to `high` = 0.90. The band keeps out cheap long shots and near-certain favourites, where the favourite–longshot bias, not a reversal, would drive the result.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision. A market already held is not bought again.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought yes, up to each trade's size, within one day. Kalshi's taker fee, 0.07 × C × P × (1 − P) rounded up to the cent, is paid on each fill.
- Exit: `hold` = 5 days after the fill, sell at the prices of trades after that time in which a taker sold yes, with the fee. A market that settles first pays its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash. The write-up also compares the rule with buying the same contracts on the same days and holding them to settlement, to separate the timing from the drift of the contracts.

## The result expected, and what refutes it

Expected: a small mean excess return over bills, under 2% a year on the bankroll, with a hit rate a little above half. The fee at a 50c price is about 1.75c a contract each way, so the reversal must be more than about 3.5c on average for the rule to earn.

The claim is refuted if the mean excess return over bills is at or below 0, if the rule does no better than holding the same contracts to settlement, or if the harness rejects it.
