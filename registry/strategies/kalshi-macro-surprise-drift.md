# Buy the side of Kalshi's next CPI and payrolls markets that the last release's surprise favours

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1224021638`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The suggested Polymarket Bitcoin series have many strategies already. The idea of a touch price from Bitcoin's volatility needs each market's strike, which the `polymarket` dataset doesn't store. The ideas from the `KALSHI-FED` report have units already. So this unit reads one of the draw's suggested signals, `release-forecasts`, which no strategy reads yet: the surprise of each CPI and payrolls release against the forecast that Kalshi's own prices implied. It trades the two monthly series, `KALSHI-CPI` and `KALSHI-PAYROLLS`. The run is unattended, so no web source was read.

This thesis was committed before any code was written or any test was run. Before it, I read the write-ups of `kalshi-payrolls-two-year-yield`, `kalshi-payrolls-small-cap-lead`, `kalshi-payrolls-stock-month` and `kalshi-cpi-breakeven-lead`, and the verdicts of the other Kalshi rules. I read no price, payout or surprise for this test.

## In brief

- **Claim:** Kalshi's CPI and payrolls prices take in too little of the last release's surprise, so the next print surprises in the same direction.
- **Rule:** In a market's last 28 days, buy yes after a print that beat Kalshi's implied median or no after a miss, at 15c to 85c, with 5% of the bankroll, and hold it.
- **Result:** Sharpe -1.28 and -2.7% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 23.3%; rejected.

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

## The test

`uv run python scripts/backtest.py kalshi-macro-surprise-drift`, one trial, from 2021-07-02 to 2026-12-24 (2,002 daily periods). The rule is `open_familyoffice/strategies/kalshi/macro/kalshi_macro_surprise_drift.py`, with its tests in `tests/test_kalshi_macro_surprise_drift.py`. It used the parameters above, and none was changed after the run. The splits below come from replays of the same rule on one series or one side. They were read after the verdict, to describe the loss.

The surprises start late: 46 for CPI, from January 2023, and 42 for payrolls, from April 2023. So the rule held only bills until April 2023.

**Corrected on 2026-12-27 (#4342).** The first run read three surprises that weren't news. In the shutdown of October and November 2025, two CPI releases and one payrolls release didn't come out on the day of their forecast. So each print was set against a forecast that was 8 to 48 days old. `release-forecasts` now leaves them out. The same rule ran again to the same end time, with no parameter changed. The first run had a Sharpe ratio of -0.90 and lost 2.2% a year, and its verdict was the same. The figures below are from the corrected run.

## The result

**Rejected.** The net return was -2.7% a year (-14.1% in total), with a Sharpe ratio of -1.28 and a drawdown of 23.3%, against bills' +3.7% a year (`backtests/kalshi-macro-surprise-drift.json`).

- **It failed the tests of skill.** The deflated Sharpe ratio is 0.001 against the level 0.95, over one trial. StepM doesn't reject a zero alpha at a family-wise error of 10%. The mean excess over bills after costs and tax is -0.017% a day. The monthly test of the excess gives a one-sided p of 0.999 over 66 months.
- **Surprises reversed more often than they repeated.** This is the claim's own premise, and the data don't support it. The table counts pairs of one surprise and the next where both reach the least size. The autocorrelation of each series from one surprise to the next is below 0, but with fewer than 50 surprises its standard error is about 0.15.

  | Release | Surprises | Same sign | Opposite sign | Autocorrelation |
  | --- | --- | --- | --- | --- |
  | CPI | 46 | 6 | 9 | -0.16 |
  | Payrolls | 42 | 11 | 15 | -0.24 |

- **Both series lost, on both sides.** The daily excess over bills sums to -34.5 points. Run alone, each part gives:

  | Series | Side | Orders filled | Settled positions won | Mean return of a position | Summed excess, points |
  | --- | --- | --- | --- | --- | --- |
  | CPI | yes | 25 | 8 of 25 | -54% | -12.6 |
  | CPI | no | 48 | 29 of 48 | +9% | -7.6 |
  | Payrolls | yes | 139 | 64 of 139 | -14% | -5.4 |
  | Payrolls | no | 102 | 28 of 94 | -29% | -5.2 |

  The parts don't add up to the whole exactly, because each runs on its own bankroll.
- **Fills and costs.** 314 of 6,542 orders filled, each at later trades. The rule asks again each day for a market that has no fill, so the count of orders is high. The fees came to 2.60% of the starting capital, so they explain less than a tenth of the loss. The mean gross exposure was 1.1%, and the rule held a contract on 58% of its days.
- **The later years lost.** By year the excess sums to -1.5 points in 2023, -1.2 in 2024, -21.9 in 2025 and -9.9 in 2026. The three worst days lost 4.5 to 5.0 points each, all in August and September 2025.
- **After the source.** The whole sample is after Bernard and Thomas's sample end (1986), so the check has no before side. The mean excess after it is -0.017% a day.

**Did the thesis hold?** No. The mean excess is below 0 and the verdict is `rejected`, and each of these refutes it. The drift that Bernard and Thomas found after earnings has no counterpart here. The thesis named the likely reason: monthly CPI and payrolls noise reverses, and a trader who follows a surprise pays for it.

**Does the opposite rule work?** This test doesn't say. The negative autocorrelation was seen after the test, and it is within two standard errors of 0. A rule that fades the last surprise would be a new trial in this unit's family. It would pay the same fees, and buying the other side is not the mirror of these fills, because an order fills only at a later taker trade on its own side.

## What it had to do without

- **Trades only, no order book.** The replay fills an order only at later trades, so the size held in each release followed the trades, not the stake.
- **Surprises before 2023.** `release-forecasts` has none for the CPI markets of 2021 and 2022, when inflation beat forecasts many times in a row. That is the period in which this claim was most likely to hold, so the test says nothing about such a run.
- **The economists' consensus.** The surprise is against Kalshi's own implied median, whose strikes are coarse and thinly traded. A part of each payrolls surprise is the error of that reading.

The first and the last are under `wanted` in the spec.

## Literature

The thesis cites only pages already in `docs/literature/` (`post-earnings-drift.md` and `kalshi-macro-calibration-bias.md`). It read no new source, as the run was unattended, so it opened no literature issue.
