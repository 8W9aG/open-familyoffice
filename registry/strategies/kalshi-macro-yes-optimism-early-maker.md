# Bid for no in Kalshi's mid-priced Fed, CPI, payrolls and GDP markets as a maker, but not in their last week

Draw `draw-1213094244`: a revise draw for a daily strategy in the prediction markets market, on `kalshi-macro-yes-optimism-maker`. This thesis was written before any test. It is a new trial in the `kalshi-macro-yes-optimism-fade` family, the family of the unit it revises. The results of the earlier members stay published.

## In brief

- **Claim:** A maker's bid for no in a mid-priced Kalshi macro market gets less adversely selected fills when it doesn't rest in the market's last week.
- **Rule:** From 30 to 7 days before the close, bid for no at the last no price when yes is from 30c to 70c, with 2% of the bankroll, held to payout.
- **Result:** Sharpe +0.51 and +6.5% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 3.8%; rejected.

## What failed in the unit it revises

`kalshi-macro-yes-optimism-maker` rested a maker's bid for no at the last no price, when a Kalshi Fed, CPI, payrolls or GDP market closed within 30 days and its yes price was from 30c to 70c. It was rejected: Sharpe +0.14, a deflated Sharpe ratio of 0.529 against 0.95, and no StepM rejection. The maker's bid did what it had to do on cost: fees fell from 6.55% to 1.22% of the starting capital, and each contract cost 52.1c with the fee, against 55.4c for the taker version. But the fills were adversely selected. No won only 46.7% of the time on the maker's fills, against 49.9% on the taker's. A bid for no fills only when a taker buys yes above the last price, and those takers were right more often than the price said.

This revision changes only one thing: when the bid rests. It keeps the markets, the band, the stake, the order type and its limit. It doesn't drop the payrolls series, which lost most in that test: to drop it would fit the rule to that result. The write-up of the earlier unit gives no split of its fills by days to close, and this thesis was written without one.

## The claim

The adverse selection in the earlier unit's fills comes mostly from a market's last week. Then the informative data for the result arrive: the last nowcasts and the related releases before the CPI print, the ADP report and jobless claims before payrolls, the last GDP nowcasts, and the Fed's blackout and the last speeches before a decision. A yes taker who trades through a maker's bid then often knows the result. From 30 to 7 days before the close, less of the result is known, so a yes taker is more likely to be the optimistic flow that Bartlett and O'Hara (2026) describe. A maker's bid for no that rests only in that window keeps the maker's low cost and gets less adversely selected fills.

## The mechanism

Bartlett and O'Hara (2026) find that Kalshi's takers buy yes more often than yes settles, and that the makers who sell yes to them earn a "YES-optimism tax". The earlier unit found that a bid that fills only on a rising yes price doesn't get that tax, because the takers who move the price are informed. Two pages in `docs/literature/` say when that informed flow comes:

- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: Kalshi's prices become more accurate near the close. So the information that moves a price arrives near the close.
- Mitts and Ofir (2026), `docs/literature/informed-trading-prediction-markets.md`: the informed bets come close to the news. That page says that a strategy that rests orders for informed buyers to hit "should avoid ... markets close to their resolution", and that "in a thin event market near news, a resting order is most likely to fill when an informed trader takes it".

So a maker who stops bidding in the last week gives up the fills that are most likely informed. The optimistic takers who lose to the bid are the yes buyers of the earlier weeks, who buy on hope and not on data.

The contrary evidence, known before this test:

- **Fewer fills.** Markets trade more near the close. A rule without the last week fills fewer orders, and the earlier unit's mean exposure was only 1.29%. So even a positive edge may not give a deflated Sharpe ratio over 0.95 with 3 trials.
- **Calibration.** Bartlett and O'Hara find the broad-based markets close to calibrated, with a gap of +0.2 percentage points. The YES-optimism tax in these markets may be too small for any order type.
- **Information doesn't wait for the last week.** A CPI or payrolls market sees news through the whole month, so the earlier weeks may be as adversely selected as the last.

## What the dependency graph says

`registry/graphs/all.json` has none of `KALSHI-FED`, `KALSHI-CPI`, `KALSHI-PAYROLLS` or `KALSHI-GDP` as a member, so no edge goes into or out of them. There is no research report `docs/tickers/KALSHI-*.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The sources

- Bartlett, R. and O'Hara, M. (2026), "Adverse Selection in Prediction Markets: Evidence from Kalshi", working paper, Stanford Law School and Cornell University. Its data run "from July 2021 through March 11, 2026" (its sample end). Its first version is dated 16 April 2026. This is the main source, as for the earlier members. Literature issue #1782.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`.
- Mitts and Ofir (2026), "From Iran to Taylor Swift: Informed Trading in Prediction Markets", reviewed in `docs/literature/informed-trading-prediction-markets.md`.

## The exact rule

- **Markets:** each Kalshi market of the Fed decision (`KALSHI-FED`), CPI (`KALSHI-CPI`), payrolls (`KALSHI-PAYROLLS`) and GDP (`KALSHI-GDP`) series.
- **When:** each day at 00:00 UTC, for each open market that closes from 7 to 30 days later (`min_days_to_close: 7`, `days_to_close: 30`). A market that closes less than 7 days later gets no bid.
- **Signal:** when the last traded yes price is from 30c to 70c (`low: 0.30`, `high: 0.70`), bid for no. Outside that band, bid for nothing.
- **Order:** a maker's bid for no, with a limit at the no price of the last trade (1 minus its yes price). As for the earlier unit, the replay fills it only at trades within a day in which a taker bought yes, at a no price strictly below the limit. It fills at the limit and pays Kalshi's maker fee.
- **Size:** each order spends 2% of the bankroll (`stake: 0.02`). The replay buys a market at most once, and holds it to its payout.
- **Benchmark:** cash.

The 7 days is set before the test, as one calendar week: the week of the related releases before a CPI or payrolls print. No other value is tried.

## The result expected, and what refutes it

Expected: fewer fills than the earlier unit, a no win rate above that unit's 46.7% at a similar cost a contract, a positive return on each dollar staked, a return a year above bills', and an edge that holds after the source's sample end of 11 March 2026.

Refuted: a no win rate on the fills at or below 46.7%, or a return on each dollar staked at or below zero. That would say that the yes takers who fill a maker's bid are informed in the earlier weeks too, so the adverse selection isn't a matter of the last week.

## The test

`scripts/backtest.py kalshi-macro-yes-optimism-early-maker` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXFED`, `KXCPI`, `KXPAYROLLS` and `KXGDP` markets, from 2 July 2021 to 13 December 2026. The data are the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/kalshi_macro_yes_optimism_early_maker.py`. It uses the `step` of `kalshi-macro-yes-optimism-maker` and removes each bid on a market that closes less than 7 days later. Its test is `tests/test_kalshi_macro_yes_optimism_early_maker.py`. Then `scripts/backtest.py kalshi-macro-yes-optimism-early-maker --family` ran the three members again, so that each record counts the family's 3 trials. Both earlier members stay rejected. The deflated Sharpe ratio of `kalshi-macro-yes-optimism-fade` is now 0.746, and that of `kalshi-macro-yes-optimism-maker` is now 0.472.

The table below comes from the same replay of each unit, with each fill recorded. It is not another trial. It gives the cost of a contract weighted by contracts, with the fee, and it splits the positions at their first fill. So its numbers for the earlier unit are a little different from that unit's published table. The counts of positions and the win rates are the same.

## The result

**Rejected.** The bankroll earned 6.5% a year, against bills' +3.7% a year. Its Sharpe ratio was +0.51 and its drawdown 3.8% (`backtests/kalshi-macro-yes-optimism-early-maker.json`). The mean excess over bills is above zero after costs, and the mean gross exposure is 1.23%. But the deflated Sharpe ratio is 0.793 against the level of 0.95, over 3 trials, and StepM doesn't reject a zero alpha. Of 5,509 orders, 389 filled, and fees were 1.06% of the starting capital. The `after the source` check reports a Sharpe ratio of +0.48 over the 277 days after the source's sample end of 11 March 2026, with a mean excess over bills below zero.

| Positions settled | This unit | Number | Cost with fee | No won | Return on each dollar | Mean return a position |
| --- | --- | --- | --- | --- | --- | --- |
| All | early maker | 378 | 49.2c | 47.4% | +13.8% | −9.1% |
| All | maker | 409 | 49.1c | 46.7% | +2.6% | −10.3% |
| CPI | early maker | 144 | 49.8c | 49.3% | −13.2% | −3.9% |
| Payrolls | early maker | 157 | 47.6c | 42.0% | +10.7% | −20.8% |
| GDP | early maker | 60 | 46.6c | 51.7% | +78.2% | +1.3% |
| Fed | early maker | 17 | 53.2c | 64.7% | +28.6% | +18.0% |
| Before 11 March 2026 | early maker | 276 | 48.5c | 47.8% | +19.5% | −8.2% |
| After 11 March 2026 | early maker | 102 | 51.6c | 46.1% | −6.5% | −11.6% |

11 positions are still open.

**Did the thesis hold?** Not in a way that the test can tell apart from chance. Its refutation test doesn't apply: no won 47.4% of the time, above the earlier unit's 46.7%, and the return on each dollar is +13.8%, above zero. But the evidence for the claim is weak:

- **The last week held few fills.** The rule made 1,556 fewer orders than the earlier unit, but only 31 fewer of them filled. The fills that the earlier unit got in the last week were a small part of its record. So the adverse selection that the earlier unit found was not mostly in the last week, as the claim said. It was in the earlier weeks too.
- **The win rate moved by noise.** 0.7 percentage points on 378 positions is much less than one standard error, which is about 2.6 points.
- **The mean position still lost.** The average position lost 9.1% of its stake. The return on each dollar is positive because a few large fills won, mostly in GDP, as for the earlier unit.
- **The edge didn't hold after the source.** After 11 March 2026, the positions lost 6.5% on each dollar, and the mean excess over bills was below zero.

So the maker's low cost stays, but a yes taker who trades through the bid is about as informed 3 weeks before the close as in the last week. The YES-optimism tax that Bartlett and O'Hara measure over all trades doesn't reach a bid that fills only on a rising yes price, in any week of the window.

## What the unit did without

- **An order book.** As for the earlier unit, the replay fills a maker's bid only at a later trade whose price goes through it. A real bid at the front of the queue would also fill at its own price, from takers who didn't move the price. Those fills may be less adversely selected, and the trades can't show them. This is still the dataset that would test the family best (`wanted` in the YAML).
- **A wider universe.** The source finds the YES optimism mostly in single-name markets, which the stored pull doesn't hold.

## Literature

- Bartlett and O'Hara (2026): #1782, already open. The other two sources have pages in `docs/literature/`. No new source was cited.
