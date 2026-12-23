# Buy the side of Kalshi's payrolls markets that a month's move in the S&P 500 favours

Draw `draw-1223030427`: an explore draw for a weekly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The suggested Polymarket Bitcoin series have many strategies already. This unit trades `KALSHI-PAYROLLS`, in the last week before each report. It tests whether the one signal that earned a live paper trade on Kalshi's GDP markets, the S&P 500's own move (`kalshi-gdp-stock-quarter`), also works on the payrolls markets. No payrolls strategy reads it yet. This thesis was committed before any code was written or any test was run. The write-ups of the earlier Kalshi payrolls and GDP rules were read first, with their results. No price, payout or fund return was read for this test.

## The claim

In the last week before a payrolls report, the side of a Kalshi payrolls market that the S&P 500's move over the last 28 days favours earns more than Treasury bills after Kalshi's fee. A rise of 3% or more favours yes (payrolls above the threshold), and a fall of 3% or more favours no.

## The mechanism

- **Stock prices take in news about growth at once.** A month's move of the S&P 500 sums up the claims, surveys and company news since the last report, as judged by a deep market.
- **Kalshi's payrolls markets are small and thin.** Wolfers and Zitzewitz (2004) list "some lag on thin markets" among a prediction market's known faults. A trader who anchors on the last report may not revise the price when stocks move.
- **Who loses:** traders on Kalshi who keep a stale view of the economy.
- **Why it may fail:**
  - Stocks also move on interest rates and on company profits. From 2023 to 2026, weak jobs news sometimes raised the hope of a cut by the Fed, and stocks rose on it. The rule's sign is wrong in those months.
  - One month's payrolls are noisy, and a month of stock returns says little about one report. A quarter's GDP covers more of the economy.
  - The consensus forecast, which Kalshi's prices likely follow, already uses the same news.
  - The related rule on small caps against large caps (`kalshi-payrolls-small-cap-lead`) was rejected. So were the rules on credit spreads, jobless claims and the unemployment rate. Only the 2-year yield's rule passed, and most of its gain came in 2026.

  The expected result is therefore a rejection.

## Hindsight

The idea comes from the results of `kalshi-gdp-stock-quarter` (Sharpe +1.09) and `kalshi-payrolls-two-year-yield` (Sharpe +0.92), which cover the same years. Stocks, yields and credit spreads often move together, so this test isn't independent of theirs. It is the ninth rule tried on the payrolls markets alone. The deflated Sharpe ratio counts only this unit's own family, which has one trial, so it understates that search. A pass here is weaker evidence than its numbers say.

## The sources

- **Main source:** Justin Wolfers and Eric Zitzewitz, "Prediction Markets", NBER Working Paper 10504, May 2004, published in the *Journal of Economic Perspectives* 18(2), 2004 (`docs/literature/prediction-markets-survey.md`). It states no sample end. It gives the month and not the day of publication, so the spec gives the year, `published: 2004`, which the harness reads as 31 December 2004. The whole Kalshi sample is after that date. The survey finds the Economic Derivatives market's payrolls forecasts no better than the consensus (a mean absolute error of 72.2 against 71.1, on 16 releases). That argues against any edge on payrolls from public news.

No source tests this rule, its signal, its window or its thresholds. They are this unit's own choices.

## What the dependency graph says

The graph has no node for `KALSHI-PAYROLLS`, and neither it nor `SPY` has a research report (`docs/tickers/`). So the thesis uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-PAYROLLS` market:

- **Window:** the market closes within `days_to_close: 7` days, and it has a trade.
- **The signal:** the log of `SPY`'s newest close, less the log of its last close at or before `lookback: 28` days before that close's date. Each close is Yahoo Finance's `Close`, as known at the decision. It isn't adjusted for dividends. The fund pays about 0.3% a quarter, so the error is small against the threshold.
- **Side:** yes after a rise of `move: 0.03` or more, no after a fall of 0.03 or more. Else nothing.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll for each market, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once.
- **Benchmark:** cash, as three-month Treasury bills.

The parameters were chosen before the test and are not searched. The window, the lookback, the price band and the stake are those of `kalshi-payrolls-two-year-yield`. The 3% threshold is that of `kalshi-payrolls-small-cap-lead`. The S&P 500's 28-day return has a standard deviation of roughly 4%, so a 3% move is common but not constant.

## The result expected, and what refutes it

Expected, if the claim holds: a return above bills after fees, with gains on both sides and from many reports, not from one.

Refuted if the mean excess over bills is at or below 0 after fees, or if the harness's verdict is `rejected`. The markets of one report share one outcome, so the sample is about one independent bet for each month since 2023, and the test has little power.
