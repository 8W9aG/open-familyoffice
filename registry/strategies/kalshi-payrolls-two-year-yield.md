# Buy the side of Kalshi's payrolls markets that a month's move in the 2-year Treasury yield favours

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1212154958`: an explore draw for a daily strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The Polymarket Bitcoin series have fourteen strategies already. This unit uses `KALSHI-PAYROLLS`, one of the draw's suggestions, and it decides each day. It reads a signal that no payrolls strategy reads yet: the 2-year Treasury yield (FRED's `DGS2`), which is registered already. This thesis was committed before any code was written or any test was run. Only the write-ups of `kalshi-payrolls-claims`, `kalshi-payrolls-adp-bridge`, `kalshi-payrolls-base-rate` and `kalshi-fed-bill-lead` were read first, never a price, a payout or a yield of this test.

## In brief

- **Claim:** Kalshi's payrolls prices lag the month's move in the 2-year Treasury yield, the bond market's running forecast of the labour market.
- **Rule:** In a market's last 7 days, buy yes after a 0.10-point rise of the 2-year yield over 28 days or no after a like fall, at 15c to 85c, with 5% of the bankroll, and hold it.
- **Result:** Sharpe +0.36 and +8.0% a year, against bills' +4.6% a year, from 2023 to 2026, with a drawdown of 13.8%; rejected.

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

## The test

`uv run python scripts/backtest.py kalshi-payrolls-two-year-yield`, one trial, from 2023-03-12 to 2026-12-12 (1,372 daily periods). The rule is `open_familyoffice/strategies/kalshi/kalshi_payrolls_two_year_yield.py`. It used the parameters above, with no other run.

## The result

**Rejected.** The net return was +12.1% a year, with a Sharpe ratio of +0.92 and a drawdown of 6.7%, against bills' +4.6% a year (`backtests/kalshi-payrolls-two-year-yield.json`).

- **It passed the tests of skill.** The deflated Sharpe ratio is 0.963 against the level 0.95, over one trial. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess over bills after costs is +0.020% a day. No earlier payrolls rule passed these: `kalshi-payrolls-claims`, `kalshi-payrolls-adp-bridge` and `kalshi-payrolls-base-rate` all failed the DSR and StepM.
- **It failed the position check, and only that check.** Its mean gross exposure was 0.38%, under the least of 1%. So most of its days held only bills. 226 of 909 orders filled, each at later trades, and the fees came to 3.72% of the starting capital. The verdict is therefore `rejected`, and the thesis's own test of refutation is met by the verdict, though not by the mean excess, which is above 0.
- **The gain is lumpy.** The daily excess over bills sums to 27.0 points, and the five best days give 25.0 of them. Each is the bar at 00:00 UTC the day after a report (5 September 2026, 8 February 2025, 6 June 2026, 9 May 2026, 4 April 2026). The worst day lost 5.9 points (2 August 2025). Of the 34 months with a trade, 20 gained and 14 lost. By year, the excess sums to 2.4 points in 2023, 0.6 in 2024, 2.4 in 2025 and 21.6 in 2026, so most of the gain is in one year. The lower tail exponent is 0.48, so errors that rest on kurtosis may not hold.
- **After the source.** All 1,372 days are after Wolfers and Zitzewitz's publication (taken as 31 December 2004), so the check has no before side. The mean excess after it is +0.020% a day.

**Did the thesis hold?** Not by the harness's standard. The sign of the edge is the one the thesis gave, and it passed the DSR, which the thesis did not expect. But the rule bought too little to count as a strategy, and its gain comes from a few reports. With about one independent bet a month, five good reports could be luck. A revision that holds more, such as a larger stake or a longer window, would be a new trial in this unit's family, and it must count this run.

## What it had to do without

- **Trades only, no order book.** The replay fills an order only at later trades, so most orders didn't fill, and the size held in each report followed the trades, not the stake.
- **No consensus forecast.** The rule can't tell a yield move that the consensus already holds from one that it doesn't.
- **A yield that moves on more than jobs.** The 2-year yield moves on inflation and the Fed's words too. The rule can't separate them.

## Literature

The thesis cites one source, Wolfers and Zitzewitz (2004), which `docs/literature/prediction-markets-survey.md` covers. No new issue was opened.

## Note, 2026-12-15: protocol version 12

From 2026-12-15 (#3123), the verdict's position check judges a discrete event run on its bets or filled orders, not on its mean gross exposure. One bet or filled order passes it. The DSR, StepM and the excess check still read the run's excess over the bills. On the rerun, the rule filled 226 orders, with a mean gross exposure of 0.41%. The position check was its only failed check, so the verdict moves from "rejected" to "paper trade". #3171 is its paper.

## Note, 2026-12-24: the record missed a report on which every position lost

The runs above read a copy of Kalshi's data that ended on 3 December 2026, although they ran to 12 and 16 December (#4034). So they held 11 positions on the payrolls report of 4 December with no payout. All 11 lost. On complete data, to the same end on 16 December, the bankroll fell 13.5% on the day after that report. The return is +8.0% a year with a Sharpe ratio of +0.36 and a drawdown of 13.8%, and the DSR is 0.758 against the level of 0.95. StepM and the excess check fail too. The verdict moves from "paper trade" to "rejected". The addendum of 2026-12-24 in [the paper](../../papers/kalshi-payrolls-two-year-yield/README.md) gives the rest.
