# Buy the side of Kalshi's CPI markets that a month's move in the 5-year breakeven favours

Draw `draw-1219193848`: an explore draw for a weekly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The idea from `docs/tickers/POLYMARKET-BTC-MONTHLY.md` (a touch price from Bitcoin's volatility) needs each market's strike, which the `polymarket` dataset doesn't store yet. The `KALSHI-FED` report's ideas are tested already (`kalshi-fed-hike-follow`, `kalshi-fed-doubt-bill-lead`, `kalshi-fed-post-decision-follow`). The Polymarket Bitcoin series have 26 strategies already. This unit uses `KALSHI-CPI`, and it trades only in each market's last week. It reads a signal that no strategy reads yet: the 5-year breakeven inflation rate (FRED's `T5YIE`), the bond market's own price of inflation. The run is unattended, so no web source was read. This thesis was committed before any code was written or any test was run. Only the write-ups of `kalshi-payrolls-two-year-yield`, `kalshi-cpi-gasoline-momentum` and the one-line results of the other Kalshi units were read first, never a price, a payout or a breakeven of this test.

## The claim

In the last week before a CPI release, the side of a Kalshi CPI market that the last 28 days' move in the 5-year breakeven inflation rate favours earns more than Treasury bills after Kalshi's fee. A rise of the breakeven favours yes (CPI's monthly change above the threshold), and a fall favours no.

## The mechanism

- **The breakeven is the bond market's running price of inflation.** It is the 5-year nominal Treasury yield less the 5-year TIPS yield. TIPS pay CPI, so a trader who expects a higher CPI print bids TIPS against nominal bonds and the breakeven rises. It moves on each release and price that bears on the month's CPI: oil and gasoline, the PPI, import prices, the ISM's prices paid, used-car auctions, and on the views of large dealers and inflation desks who forecast the print item by item.
- **Kalshi's CPI markets are small and retail.** Wolfers and Zitzewitz (2004) list "some lag on thin markets" among a prediction market's known faults. A trader who sets a price on last month's print and a round consensus may not revise it when the bond market moves.
- **The same rule on payrolls passed.** `kalshi-payrolls-two-year-yield` bought the side of the payrolls markets that the 2-year yield's 28-day move favoured, in each market's last 7 days, and the harness gave it `paper trade`. This unit asks whether the same lead holds for CPI with the bond market's inflation price in place of its rates price. It is another market and another signal, so it is a trial of its own and not a revision.
- **Who loses:** traders who anchor on the last print or on the consensus, and who don't revise their price when the bond market moves.
- **Why it may fail:** a 5-year breakeven prices five years of inflation, and most of its daily move is oil and risk appetite (TIPS are less liquid, so the breakeven falls in a sell-off). A month's change in it is a weak forecast of one month's CPI. The repo's gasoline rules on CPI (`kalshi-cpi-gasoline-momentum` and its revisions) earned above bills and were still rejected, so energy news alone has not been enough. The economists' consensus, which Kalshi's prices likely follow, already uses the same news. The expected result is therefore a rejection.

## The sources

- **Main source:** Justin Wolfers and Eric Zitzewitz, "Prediction Markets", NBER Working Paper 10504, May 2004, published in the *Journal of Economic Perspectives* 18(2), 2004 (`docs/literature/prediction-markets-survey.md`). It states no sample end. It gives the month and not the day of publication, so the spec gives the year, `published: 2004`, which the harness reads as 31 December 2004. The whole Kalshi sample is after that date.
- `kalshi-payrolls-two-year-yield`: the rule's shape, its window, lookback, price band, stake and threshold.
- `docs/literature/kalshi-macro-calibration-bias.md`: Kalshi's CPI prices show a calibration bias in sample that doesn't persist from release to release. That argues against a fixed bias, and leaves room only for news that the price hasn't taken in.

No source tests this rule, its window or its thresholds. They are this unit's own choices, copied from `kalshi-payrolls-two-year-yield` and not tuned.

## What the dependency graph says

The graph has no node for `KALSHI-CPI` (`registry/graphs/all.json` has `fred/T10YIE` but no Kalshi series and no `T5YIE`), and there is no research report on it (`docs/tickers/`). So the thesis uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-CPI` market:

- **Window:** the market closes within `days_to_close: 7` days, and it has a trade.
- **The signal:** the last value of `T5YIE` known at the decision, less the last value at or before 28 days (`lookback: 28`) before that value's date, in percentage points. FRED's store reads each value as known then.
- **Side:** yes after a rise of `move: 0.10` points or more, no after a fall of 0.10 points or more. Else nothing.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll for each market, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once, on the first day that it qualifies. An order not filled before the release is cancelled (`events: CPI-RELEASE`).
- **Benchmark:** cash. Idle cash earns the bill rate.

## The result expected, and what refutes it

Expected, if the claim holds: a return above bills after fees, with gains on both sides and from many releases, not from one.

Refuted if the mean excess over bills is at or below 0 after fees, or if the harness's verdict is `rejected`. The markets of one release share one outcome, so the sample is about one independent bet for each month since 2021, and the test has little power.
