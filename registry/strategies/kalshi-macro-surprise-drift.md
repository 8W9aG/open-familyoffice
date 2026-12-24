# Buy the side of Kalshi's next CPI and payrolls markets that the last release's surprise favours

Draw `draw-1224021638`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The suggested Polymarket Bitcoin series have many strategies already. The idea of a touch price from Bitcoin's volatility needs each market's strike, which the `polymarket` dataset doesn't store. The ideas from the `KALSHI-FED` report have units already. So this unit reads one of the draw's suggested signals, `release-forecasts`, which no strategy reads yet: the surprise of each CPI and payrolls release against the forecast that Kalshi's own prices implied. It trades the two monthly series, `KALSHI-CPI` and `KALSHI-PAYROLLS`. The run is unattended, so no web source was read.

This thesis was committed before any code was written or any test was run. Before it, I read the write-ups of `kalshi-payrolls-two-year-yield`, `kalshi-payrolls-small-cap-lead`, `kalshi-payrolls-stock-month` and `kalshi-cpi-breakeven-lead`, and the verdicts of the other Kalshi rules. I read no price, payout or surprise for this test.

## The claim

In the four weeks before a CPI or payrolls release, the side of a Kalshi market that the last release's surprise favours earns more than Treasury bills after Kalshi's fee. When the last print beat the median that Kalshi's prices implied, the rule buys yes (the next print is above the threshold). When it missed, the rule buys no.

## The mechanism

- **Forecasters may revise too little after a surprise.** Bernard and Thomas (1989) find that stock prices keep moving in the direction of an earnings surprise. A quarter to two fifths of the 60-day drift comes at the next quarter's announcement. So the market is surprised twice in the same direction, because its forecast took in too little of the first surprise. This unit asks the same question of a monthly release: does a surprise predict the sign of the next one?
- **The economy's shocks last longer than a month.** A rise in rents or a slowdown in hiring runs over several releases. A trader who treats a surprise as noise prices the next month too close to the old consensus.
- **Who loses:** traders on Kalshi who anchor the next month's price on the forecast from before the surprise.
- **Why it may fail:**
  - Payrolls and CPI each have large monthly noise. A strike, a storm or a jump in fuel prices often reverses in the next month. Then a surprise predicts nothing, or the opposite sign.
  - A surprise is public, and it is the most watched number of the month. It is the news that the price is least likely to miss.
  - `docs/literature/kalshi-macro-calibration-bias.md` finds that the calibration bias of Kalshi's CPI prices doesn't persist from one release to the next (a mean AR(1) coefficient of −0.038). That is a test with little power, but it argues against this claim.
  - The base-rate rules (`kalshi-cpi-base-rate` and `kalshi-payrolls-base-rate`), which also bet on the persistence of past prints, were rejected.

  The expected result is therefore a rejection.

## The sources

- **Main source:** Victor L. Bernard and Jacob K. Thomas, "Post-Earnings-Announcement Drift: Delayed Price Response or Risk Premium?", *Journal of Accounting Research* 27 (Supplement), 1989 (`docs/literature/post-earnings-drift.md`). Its sample ends in 1986 and it was published in 1989, so the whole Kalshi sample is after both. It studies stocks, not economic releases, so it supports the mechanism only by analogy.
- **Against it:** `docs/literature/kalshi-macro-calibration-bias.md`, as above.

No source tests this rule, its window or its thresholds. They are this unit's own choices.

## Hindsight

Many rules have been tried on Kalshi's CPI and payrolls markets over the same years, and nearly all were rejected. The deflated Sharpe ratio counts only this unit's own family, which has one trial, so it understates that search. A pass here would be weaker evidence than its numbers say.

## What the dependency graph says

`registry/graphs/all.json` has no node for Kalshi's series or for `release-forecasts`, and there is no research report on `KALSHI-CPI` or `KALSHI-PAYROLLS` (`docs/tickers/`). So the thesis uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-CPI` and `KALSHI-PAYROLLS` market:

- **Window:** the market closes within `days_to_close: 28` days, and it has a trade.
- **The signal:** the newest `surprise` of the market's own release (`CPI-SURPRISE` for CPI, `NFP-SURPRISE` for payrolls) known at the decision. It is the print less the median that Kalshi's prices implied 30 minutes before the release. It is known from the settlement of the release's markets.
- **Age:** the surprise is at most `max_age: 40` days old. An event whose strikes don't bracket a median has no surprise, and then the rule doesn't use an older one.
- **Side:** yes when the surprise is at or above the series' least size, no when it is at or below minus that size, else nothing. The least size is `cpi_surprise: 0.1` percentage points, which is one step of the print, and `payrolls_surprise: 25000` jobs.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll for each market, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once. An order not filled before the release is cancelled.
- **Benchmark:** cash, as three-month Treasury bills.

The parameters were chosen before the test and are not searched. The price band and the stake are those of `kalshi-payrolls-two-year-yield`. Twenty-eight days is the time from one release to the next. Forty days allows for a late release and for no more.

## The result expected, and what refutes it

Expected, if the claim holds: a return above bills after fees, with gains on both series, on both sides and from many releases, not from one.

Refuted if the mean excess over bills is at or below 0 after fees, or if the harness's verdict is `rejected`. The markets of one release share one outcome, so the sample is about two independent bets a month, and the test has little power.
