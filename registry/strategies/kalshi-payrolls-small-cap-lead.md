# Buy the side of Kalshi's payrolls markets that a month of small caps against large caps favours

Draw `draw-1213111807`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill (`event_contracts.DATASETS` reads only `kalshi` and `polymarket`). The Polymarket Bitcoin series have many strategies already. So this unit trades `KALSHI-PAYROLLS`, a monthly contract series that the draw suggests. Its signal is the price of small-company stocks against large-company stocks: the iShares Russell 2000 ETF (`IWM`) against the SPDR S&P 500 ETF (`SPY`), both registered from Yahoo Finance. No payrolls strategy reads stock prices yet. The draw's suggested signals don't fit a payrolls market: `alpha-vantage-prices` holds only delisted stocks, and `spinco-prices-av`, `congress-trades` and `football-data` say nothing about jobs. This thesis was committed before any code was written or any test was run. Before it, I read the write-ups of `kalshi-payrolls-two-year-yield`, `kalshi-payrolls-claims`, `kalshi-payrolls-adp-bridge` and `kalshi-payrolls-base-rate`, and the verdicts of the payrolls and GDP stock rules. I read no price, payout or fund close for this test.

## The claim

In the two weeks before a payrolls report, the side of a Kalshi payrolls market that the last 28 days' move of small caps against large caps favours earns more than Treasury bills after Kalshi's fee. When `IWM` beat `SPY` by 3% or more, the rule buys yes (payrolls above the threshold). When it lagged by 3% or more, the rule buys no.

## The mechanism

- **Small companies sell at home, and employ at home.** The Russell 2000's firms earn most of their sales in the United States, and they are more cyclical and more labour-intensive than the S&P 500's large, global firms. So the return of small caps over large caps nets out the global and the sector moves of the market, and keeps much of the news about the domestic economy. Many people trade stocks every day. Their month of trading sums up the claims, surveys and company news that bear on hiring.
- **Kalshi's payrolls markets are small and thin.** Wolfers and Zitzewitz (2004) list "some lag on thin markets" among a prediction market's known faults. A trader who anchors on the last report or on the consensus may not revise their price when the stock market's view of the domestic economy moves.
- **Who loses:** traders on Kalshi who keep a stale view of the labour market.
- **Why it may fail:**
  - Small caps carry more floating-rate debt than large caps, so they also move on the Fed. From 2023 to 2026, weak jobs news often raised the hope of a cut, and small caps rallied on it. In those months the sign of this rule is the wrong one.
  - Large caps in this sample moved on a few large technology firms. Their run can make small caps lag with no news about jobs.
  - The consensus forecast, which Kalshi's prices likely follow, already uses the same news.
  - Four earlier payrolls rules were rejected. The one that read a market price, `kalshi-payrolls-two-year-yield`, passed the DSR and StepM but held too little (a mean gross exposure of 0.38%). The GDP rule on the S&P 500 (`kalshi-gdp-stock-quarter`) was rejected for the same reason.

  The expected result is therefore a rejection.

## The sources

- **Main source:** Justin Wolfers and Eric Zitzewitz, "Prediction Markets", NBER Working Paper 10504, May 2004, published in the *Journal of Economic Perspectives* 18(2), 2004 (`docs/literature/prediction-markets-survey.md`). It states no sample end. It gives the month and not the day of publication, so the spec gives the year, `published: 2004`, which the harness reads as 31 December 2004. The whole Kalshi sample is after that date. The survey finds the Economic Derivatives market's payrolls forecasts no better than the consensus (a mean absolute error of 72.2 against 71.1, on 16 releases). That argues against any edge on payrolls from public news.

No source tests this rule, its signal, its window or its thresholds. They are this unit's own choices.

## What the dependency graph says

The graph has no node for `KALSHI-PAYROLLS`, and there is no research report on it (`docs/tickers/`). The report on `IWM` (section 4, through 2026-12-09) says that the latest build has no usable edge for it. So the thesis uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-PAYROLLS` market:

- **Window:** the market closes within `days_to_close: 14` days, and it has a trade.
- **The signal:** the log of `IWM`'s close over `SPY`'s close on the newest day that both have, less that log on the last day at or before `lookback: 28` days before it. Each close is Yahoo Finance's `Close`, as known at the decision. A close isn't adjusted for dividends. Both funds pay theirs each quarter, in the same months, so over 28 days the error is small.
- **Side:** yes after a rise of `move: 0.03` or more, no after a fall of 0.03 or more. Else nothing.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll for each market, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once, on the first day that it qualifies.
- **Benchmark:** cash, as three-month Treasury bills.

The parameters were chosen before the test and are not searched. The price band and the stake are those of `kalshi-payrolls-claims` and `kalshi-payrolls-two-year-yield`. Twenty-eight days covers the month of news since the last report. Fourteen days gives more days to fill than the 7 of the yield rule, whose orders mostly didn't fill, and it still ends at the report. The 28-day return of `IWM` over `SPY` has a standard deviation of roughly 3% in calm years, so a 3% move keeps the rule out of months with no news.

## The result expected, and what refutes it

Expected, if the claim holds: a return above bills after fees, with gains on both sides and from many reports, not from one.

Refuted if the mean excess over bills is at or below 0 after fees, or if the harness's verdict is `rejected`. The markets of one report share one outcome, so the sample is about one independent bet for each month since 2023, and the test has little power.
