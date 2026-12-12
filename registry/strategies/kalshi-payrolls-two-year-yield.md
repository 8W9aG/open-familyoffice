# Buy the side of Kalshi's payrolls markets that a month's move in the 2-year Treasury yield favours

Draw `draw-1212154958`: an explore draw for a daily strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series have fourteen strategies already. This unit uses `KALSHI-PAYROLLS`, one of the draw's suggestions, and it decides each day. It reads a signal that no payrolls strategy reads yet: the 2-year Treasury yield (FRED's `DGS2`), which is registered already. This thesis was committed before any code was written or any test was run. Only the write-ups of `kalshi-payrolls-claims`, `kalshi-payrolls-adp-bridge`, `kalshi-payrolls-base-rate` and `kalshi-fed-bill-lead` were read first, never a price, a payout or a yield of this test.

## The claim

In the last week before a payrolls report, the side of a Kalshi payrolls market that the last 28 days' move in the 2-year Treasury yield favours earns more than Treasury bills after Kalshi's fee. A rise of the yield favours yes (payrolls above the threshold), and a fall favours no.

## The mechanism

- **The 2-year yield is the bond market's running forecast of the labour market.** It moves on each release that bears on employment: weekly claims, ADP, the ISM surveys' employment indexes, JOLTS, the Conference Board's labour differential, and on the views of large dealers and funds. A month's rise says that, on net, the news pointed to a stronger economy and a tighter Fed.
- **Kalshi's payrolls markets are small and thin.** Wolfers and Zitzewitz (2004) list "some lag on thin markets" among a prediction market's known faults. A retail trader who sets a price on one release and not on the month's flow of news may lag the bond market.
- **Who loses:** traders who anchor on the last report or on a round consensus, and who don't revise their price when the bond market moves.
- **Why it may fail:** the 2-year yield moves on inflation news and on the Fed's own words as much as on jobs. From 2023 to 2026 the CPI and the FOMC moved it more than employment did, so much of a month's move says nothing about payrolls. The consensus forecast, which Kalshi's prices likely follow, also already uses the same news. The two other payrolls signals tried (`kalshi-payrolls-claims` and `kalshi-payrolls-adp-bridge`) were rejected, and so was `kalshi-fed-bill-lead`, which applied the same kind of rule with bill yields to the Fed markets. The expected result is therefore a rejection.

## The sources

- **Main source:** Justin Wolfers and Eric Zitzewitz, "Prediction Markets", NBER Working Paper 10504, May 2004, published in the *Journal of Economic Perspectives* 18(2), 2004 (`docs/literature/prediction-markets-survey.md`). It states no sample end. It gives the month and not the day of publication, so the spec gives the year, `published: 2004`, which the harness reads as 31 December 2004. The whole Kalshi sample is after that date. The survey finds the Economic Derivatives market's payrolls forecasts no better than the consensus (a mean absolute error of 72.2 against 71.1, on 16 releases). That argues against any edge on payrolls from public news.

No source tests this rule, its window or its thresholds. They are this unit's own choices.

## What the dependency graph says

The graph has no node for `KALSHI-PAYROLLS`, and there is no research report on it (`docs/tickers/`). So the thesis uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-PAYROLLS` market:

- **Window:** the market closes within `days_to_close: 7` days, and it has a trade.
- **The signal:** the last value of `DGS2` known at the decision, less the last value at or before 28 days (`lookback: 28`) before that value's date, in percentage points. FRED's store reads each value as known then.
- **Side:** yes after a rise of `move: 0.10` points or more, no after a fall of 0.10 points or more. Else nothing.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll for each market, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once, on the first day that it qualifies.
- **Benchmark:** cash, as three-month Treasury bills.

The parameters were chosen before the test and are not searched. The price band and the stake are those of `kalshi-payrolls-claims`. Twenty-eight days covers the month of news since the last report. Seven days holds the week of the report. A 0.10-point move is about one standard deviation of the 2-year yield's 28-day change in calm years, so the rule stays out of the months of no news.

## The result expected, and what refutes it

Expected, if the claim holds: a return above bills after fees, with gains on both sides and from many reports, not from one.

Refuted if the mean excess over bills is at or below 0 after fees, or if the harness's verdict is `rejected`. The markets of one report share one outcome, so the sample is about one independent bet for each month since 2023, and the test has little power.
