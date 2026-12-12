# Fade a quiet day's large move in Kalshi's Fed, CPI and payrolls markets, read from each day's volume-weighted price

## The claim

When the volume-weighted yes price of a Kalshi Fed, CPI or payrolls market over the last day is 10c or more from its volume-weighted price over the day before, each day traded at least 100 contracts, and neither day held a CPI release, an Employment Situation release or an FOMC statement, the price has moved too far. So buy the side that the move went against, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## What it revises

This is a revision of `kalshi-daily-vwap-reversal`, a new trial in the family of `kalshi-daily-reversal`, and its third. `kalshi-daily-vwap-reversal` read a day's move from the day's volume-weighted price. It earned +6.1% a year against bills' +3.7%, with a Sharpe ratio of +0.53, but it was rejected: its deflated Sharpe ratio was 0.87 over 2 trials, under the level of 0.95, and its mean gross exposure of 0.66% was under the harness's least of 1%. Its write-up gives two failures:

- CPI's 79 positions lost 23.1% each on average. "A day's broad CPI move held more often than it reversed." The write-up names the cause that it could not test: "A broad move on the day of a CPI release is news, which the mechanism does not say reverses, and the rule cannot tell it from order pressure."
- The exposure was under the harness's least.

This revision makes two changes, and keeps everything else:

1. It fades a move only when the two days that it compares held none of the releases that settle the three series: a CPI release, an Employment Situation release (payrolls) or an FOMC statement. The days come from the registered `macro-calendar` dataset (`release.10`, `release.50` and `fomc.statement`), each known before it happens. This rule is the same for all three series. It does not choose payrolls, which the earlier write-up's split found after its test.
2. It stakes 5% of the bankroll per order in place of 2%, so that the exposure can clear the harness's least of 1%. This is the stake of the maker revisions in the Kalshi dip and jump families. It scales each position, and does not change which positions are taken.

## The mechanism

Sung et al. (2019) studied 6,058 markets on a betting exchange. They found that rising odds lead to under-estimates and falling odds to over-estimates, and that "the relationship is consistent with participants over-reacting to price movements". The over-reaction is to a price move, not to information. A move on the day of a release that bears on the market is information. In these markets the release of the month before (the last CPI print for the next CPI market, the last payrolls report for the next payrolls market, an FOMC statement for the next meeting's market) changes the chance of each outcome. Such a move should hold, as `kalshi-momentum` found for a week's CPI move. A move on a day with none of these releases is more likely order pressure: traders who buy after the move at the moved price, and who lose to the rule when the price comes back. The rule takes the reversal as a taker, so the reversal must be large enough to pay the taker's fee.

## The sources

- Sung, M.-C., McDonald, D. C. J., Johnson, J. E. V., Tai, C.-C. and Cheah, E.-T. (2019), "Improving prediction market forecasts by detecting and correcting possible over-reaction to price movements", *European Journal of Operational Research*. The family's main source. The page that could be read states no sample end, so the spec gives only the year of publication, 2019. Its review is open as #1743.
- The `macro-calendar` dataset (`registry/datasets/macro-calendar.yaml`), for the days of the releases. FRED's release days are known from 00:00 ET of the day before, and FOMC statements from 1 January of their year.
- No web search was made: this is an unattended run (#1528).

## What the dependency graph says

No ticker report exists for `KALSHI-FED`, `KALSHI-CPI` or `KALSHI-PAYROLLS` in `docs/tickers/`, and the graph builds on daily price series, not on contract series. The thesis uses no graph edge.

## The exact rule

The rule of `kalshi-daily-vwap-reversal`, with one more condition and a larger stake:

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, with their earlier series.
- Decision: once a day, at 00:00 UTC, for each open market that closes within `days_to_close` = 30 days. Each market is bought at most once.
- Move: the volume-weighted mean yes price of the market's trades in the last `lookback` = 1 day, against that of the `lookback` days before them. Each span must trade at least `min_contracts` = 100 contracts.
- Quiet: no bar of `release.10` (CPI), `release.50` (Employment Situation) or `fomc.statement` from the `macro-calendar` dataset has a time in the two spans, from 2 × `lookback` before the decision to the decision.
- Side: after a rise of `move` = 10c or more, buy no. After a fall of 10c or more, buy yes. Only when the yes price now is from 1 − `cap` = 15c to `cap` = 85c.
- Stake: `stake` = 5% of the bankroll per market.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement. Idle cash earns the bill rate.
- Benchmark: cash.

The three releases and the 5% stake are fixed before the test. The releases are those that settle the three series. They are not chosen from the earlier unit's results by series.

## The result expected, and what refutes it

Expected: fewer orders than `kalshi-daily-vwap-reversal`, a smaller loss on CPI positions, a mean return of a position above 0 after fees, and a mean gross exposure above 1%.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. If its deflated Sharpe ratio, over the family's 3 trials, is not above `kalshi-daily-vwap-reversal`'s, leaving out release days did not repair what failed there.
