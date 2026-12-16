# Buy the side of Kalshi's payrolls markets that the unemployment rate's three-month trend favours

Draw `draw-1216203138`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The ideas from the `KALSHI-FED` report each have a unit already (`kalshi-fed-hike-follow`, `kalshi-fed-doubt-bill-lead` and `kalshi-fed-post-decision-follow`). The `POLYMARKET-BTC-MONTHLY` idea needs each market's strike, which our copy doesn't hold, and two open draws already test that series' monthly markets. This unit uses `KALSHI-PAYROLLS`, one of the draw's suggestions, whose reports come once a month. It reads a signal that no payrolls strategy reads yet: the unemployment rate (FRED's `UNRATE`), which is registered already. This thesis was committed before any code was written or any test was run. Only the write-ups of `kalshi-payrolls-two-year-yield`, `kalshi-payrolls-base-rate`, `kalshi-payrolls-claims` and `kalshi-gdp-financial-conditions-downside` were read first, never a price, a payout or an unemployment rate of this test.

## The claim

In the 30 days before a payrolls report, the side of a Kalshi payrolls market that the unemployment rate's three-month trend favours earns more than Treasury bills after Kalshi's fee. A rising trend favours no (payrolls at or below the threshold), and a falling trend favours yes.

## The mechanism

- **The labour market has momentum.** A rise in the unemployment rate means that firms hire less and lay off more. Those who lose their jobs spend less, which cuts hiring again. So a trend in the rate tends to go on for months, and payroll gains are smaller while it rises. The three-month mean takes out most of the household survey's noise from one month to the next.
- **Kalshi's payrolls prices may anchor on the payroll prints.** The payrolls report gives two surveys. The payroll count is the one the markets settle on, and its last prints and their revisions are what traders read. The household survey's unemployment rate, released in the same report, is a second view of the same labour market, and a slow one that traders may not weigh. Wolfers and Zitzewitz (2004) list "some lag on thin markets" among a prediction market's faults.
- **Who loses:** traders who set their price from the last payroll print or a round consensus, and not from the trend of the labour market as a whole.
- **Why it may fail:** the household survey and the payroll survey often disagree from month to month. From 2023 to 2026 the rate rose partly because more people joined the labour force, not only because hiring slowed, and payrolls kept growing. The consensus forecast, which Kalshi's prices likely follow, already reads the rate. The other payrolls rules from public data (`kalshi-payrolls-claims`, `kalshi-payrolls-adp-bridge`, `kalshi-payrolls-base-rate`) were rejected. Only `kalshi-payrolls-two-year-yield` reached "paper trade", and its gain came from a few reports. The expected result is therefore a rejection.

## The sources

- **Main source:** Justin Wolfers and Eric Zitzewitz, "Prediction Markets", NBER Working Paper 10504, May 2004, published in the *Journal of Economic Perspectives* 18(2), 2004 (`docs/literature/prediction-markets-survey.md`). It states no sample end. It gives the month and not the day of publication, so the spec gives the year, `published: 2004`, which the harness reads as 31 December 2004. The whole Kalshi sample is after that date. The survey finds the Economic Derivatives market's payrolls forecasts no better than the consensus, which argues against any edge on payrolls from public news.
- **The signal's form:** the three-month mean of the unemployment rate against an earlier value is the form that `tlt-unemployment-trend` and `commodities-unless-unemployment-jumps` use in this registry. This run was unattended, so it read no outside source on the rate's momentum.

No source tests this rule, its window or its thresholds. They are this unit's own choices.

## What the dependency graph says

The graph has no node for `KALSHI-PAYROLLS` or for `UNRATE`, and there is no research report on `KALSHI-PAYROLLS` (`docs/tickers/`). So the thesis uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-PAYROLLS` market:

- **Window:** the market closes within `days_to_close: 30` days, and it has a trade.
- **The signal:** the mean of the last `months: 3` monthly values of `UNRATE` known at the decision, less the mean of the 3 values before them, in percentage points. FRED's store reads each value as known then, with its revisions.
- **Side:** no after a rise of `move: 0.10` points or more, yes after a fall of 0.10 points or more. Else nothing.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll for each market, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once, on the first day that it qualifies.
- **Benchmark:** cash, as three-month Treasury bills.

The parameters were chosen before the test and are not searched. The price band, the window and the stake are those of `kalshi-payrolls-claims` and `kalshi-payrolls-base-rate`. Three months is the mean that `tlt-unemployment-trend` uses. The rate is published to 0.1 points, so a move of 0.10 in the three-month mean is the smallest move that is more than one rounding step in a single month.

## The result expected, and what refutes it

Expected, if the claim holds: a return above bills after fees, from many reports, not from one.

Refuted if the mean excess over bills is at or below 0 after fees, or if the harness's verdict is `rejected`. The markets of one report share one outcome, so the sample is about one independent bet for each month since 2023, and the test has little power.
