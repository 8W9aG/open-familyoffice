# Follow the next Fed meeting's repricing in the day after a statement

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1215195852`: an explore draw for an hourly strategy in the prediction markets market. This thesis was written before any test. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads the `polymarket-prices` dataset, which has prices with no size and no side, so the contract replay can't fill it (`event_contracts.DATASETS`). The draw's ideas all come from the research report on `KALSHI-FED`, so this unit tests the third of them, "A move after the decision", on Kalshi's Fed markets. The hourly horizon fits: the rule acts only in the 24 hours after each statement, hour by hour, and Kalshi's trades give the replay a price at each hour, not Yahoo's bars.

## In brief

- **Claim:** A move of 10c in the next Fed meeting's most doubtful Kalshi market in the day after a statement keeps going for five days.
- **Rule:** In the 24 hours after a statement, buy the side of a 10c move in the next meeting's threshold nearest 50c, with 10% of the bankroll, and sell five days later.
- **Result:** Sharpe -0.78 and +3.1% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 1.9%; rejected.

## The claim

In the 24 hours after an FOMC statement, the price of the next meeting's most doubtful threshold moves as the market reads the statement and the press conference. A move of 10c or more from its price before the statement doesn't finish in that day: it keeps going over the next days. So buying the side of the move, as a taker who pays Kalshi's fee, and selling it five days later, earns more than the bill rate on the money staked.

## The mechanism

- **Slow readers.** The statement, the dot plot and the press conference come out within an hour. Bond and futures traders price them at once. Kalshi's Fed markets for the next meeting trade little (`kalshi-fed-bill-lead` found most far orders unfilled), and many of their traders are retail, who read the news later. So the first move after a statement may be only part of the move.
- **Who loses:** the traders who leave quotes at prices from before the statement, or who sell into the first move because it looks large.
- **Why it may fail.** `../literature/kalshi-contract-efficiency.md` finds that momentum rules on Kalshi lose money, because prices already forecast well (it leaves out the Fed markets). `kalshi-momentum` (+0.02) and `kalshi-weekly-vwap-momentum` (+0.07) were rejected. `../literature/informed-trading-prediction-markets.md` says that informed flow comes near news, so the first move may be all of the information, and a taker who follows it buys from no one who is wrong.

## The sources

- **The research report on `KALSHI-FED`, section 8** (`docs/tickers/KALSHI-FED.md`, `data_through: 2026-12-14`). Its rule: "look at the next meeting's nearest threshold in the 24 hours after a settlement. If it moves more than 10c, buy the side of the move and hold for five days." Its example is October 2026, when the next threshold's price fell from 70c to 3c over a month. The report read the full history to its `data_through`, so the idea carries hindsight. The spec sets `sample_end: 2026-12-14`, and it states no publication date, so it gets none. No span after the source exists yet, so the `after the source` check can't judge it.
- **Mitts and Ofir (2026),** "From Iran to Taylor Swift: informed trading in prediction markets" (`docs/literature/informed-trading-prediction-markets.md`), on informed flow near news. It argues against the claim.

## What the dependency graph says

The dependency graph has no edge to or from `KALSHI-FED`, because the series has no price (section 4 of the report). This rule uses no edge.

## The rule

Each hour, for Kalshi's Fed decision markets (`KALSHI-FED`):

1. Let *s* be the time of the last FOMC statement at or before the decision (the ticker's `events`, `FOMC-STATEMENT`). Act only when the decision is less than `window` = 24 hours after *s*.
2. The next meeting is the open markets with the earliest close after the decision. Its threshold in doubt is the market whose last trade at or before *s* is nearest 50c (the market id breaks a tie). It needs a trade at or before *s* and a trade in the last `fresh` = 1 hour.
3. The move is its last yes price less its yes price at *s*, in whole cents. When it rose by `move` = 10c or more, buy yes. When it fell by 10c or more, buy no.
4. Buy only a side priced from `low` = 5c to `high` = 95c, with `stake` = 10% of the bankroll, as a taker who pays Kalshi's fee within the hour. Sell it as a taker `hold` = 5 days after the last fill, or hold it to its payout if it settles first.

The replay buys a market at most once, so a meeting gives at most one position. The idea gave no stake. Other Fed rules staked 2% in many markets at once. This rule holds one market for five days about eight times a year, so 10% keeps its mean exposure near the harness's least of 1%.

## The result expected, and what refutes it

Expected: a mean return on each position, after fees, above zero, with most of the gains at the meetings that changed the path, such as September and October 2026. The report's refutation: a mean return after fees at or below 0 over the positions. A return a year at or below bills', or a `rejected` verdict, also counts against it. Fewer than 20 positions would leave the test too small to judge.

## The test

`scripts/backtest.py kalshi-fed-post-decision-follow` ran the rule once through the hourly contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's Fed decision markets (`KXFED` and the earlier `FED` series), from 4 July 2021 to 15 December 2026. The statement times are the bars of `FOMC-STATEMENT`, the ticker's `events`. The rule is `open_familyoffice/strategies/kalshi/kalshi_fed_post_decision_follow.py`, and its tests are in `tests/test_kalshi_fed_post_decision_follow.py`. It is one trial.

## The result

**Rejected.** The bankroll earned +3.1% a year against bills' +3.7% a year: a total of +18.2% against bills' +22.1%. Its Sharpe ratio was -0.78 and its drawdown 1.9% (`backtests/kalshi-fed-post-decision-follow.json`). Its mean gross exposure was 0.02%, under the harness's least of 1%, and it was in the market on 4.5% of days. The deflated Sharpe ratio is 0.03 against the level of 0.95, and StepM doesn't reject.

The thesis did not hold. 17 of the 40 statements from 2022 to December 2026 gave a signal. 140 hourly orders gave 15 positions, one a meeting, because an order fills only at later taker trades on its side. $10,325 was staked, with $464 of fees. The 42 sales and settlements lost a mean of 18.4% and a median of 8.3% on their cost, and only 9 of them gained. By meeting, the positions lost $3,529 net, and only 3 of the 15 meetings gained (January 2024, November 2024 and May 2025). The losses came from moves that reversed: after the July 2023 statement, yes on "above 5.50%" in September went from 42c to 23c in five days, and after the July 2025 statement, yes on "above 4.25%" in September went from 65c to 18c. That one position lost $2,282.

The same holds with no fill model. For each of the 17 signals, the side's last trade five days after the decision was below its price at the decision 10 times and the same once, with a mean change of -8.2% and a median of -3.4%. So the first day's move overshot as often as it continued. This agrees with `../literature/kalshi-contract-efficiency.md`, which finds that momentum rules on Kalshi lose money, and with the informed-flow view: the first move held the news.

The report's example didn't trade. After the October 2026 statement, the threshold in doubt was "above 4.00%" in December, and it moved less than 10c in the first day. Its fall from 70c to 3c took a month. After the September 2026 statement, the rule bought yes on "above 4.00%" in October at 50c, and lost.

**After the source.** The report's `data_through` is 14 December 2026, one day before the end of the run, so no span after the source exists to judge.

## What it had to do without

- **No order book.** An order fills only at later taker trades on its side, so 125 of 140 orders found no fill, and the fills were small. Kalshi's historical order book is already `wanted` by the other Fed rules.
- **Stale prices at the statement.** The threshold in doubt is read from each market's last trade by the statement, which can be weeks old. In some meetings this chose a market far from the rate, such as "above 5.25%" in March 2026, whose last trade was an early one near 50c. Quotes at the statement would choose the threshold in doubt better.
- **A short sample.** Kalshi's Fed markets start in 2021, so the test has 15 positions, under the 20 that the thesis named as too few to judge. The paper check on all 17 signals points the same way.

## Literature

The thesis cites the research report on `KALSHI-FED`, `docs/literature/informed-trading-prediction-markets.md` and `docs/literature/kalshi-contract-efficiency.md`. Each is already in the repo, so this unit opened no literature issue. The run was unattended, so it searched for no new source.
