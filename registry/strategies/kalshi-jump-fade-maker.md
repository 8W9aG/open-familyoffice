# Bid as a maker for a day for the Kalshi Fed, CPI or payrolls side that fell 10c or more in an hour

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1208185118`: a revise draw for an hourly strategy in the prediction markets market. It revises `kalshi-hourly-jump-fade` as the second trial in its family. This thesis was written before any test.

`kalshi-hourly-jump-fade` bought the side that fell 10c or more in an hour, as a taker, within the next hour. Its positions earned +1.3% on each dollar staked, but the bankroll earned only the bill rate, and the unit was rejected. Its write-up gives three failures, and this revision addresses each one:

1. **It looked for the wrong counterparty.** A taker's fill needs a later trade in which another taker bought the same side. After a jump, takers are selling that side. The replay recorded 177 fills from 1,074 requests. The other 897 requests could include skipped repeats. This revision rests a bid, which those sellers can fill.
2. **An order lived for one hour, and its stake was 2%.** The mean gross exposure was 0.47%, under the harness's least of 1%. This revision leaves the bid on the book for 24 hours and stakes 5%, the two values that `kalshi-quiet-dip-maker` fixed for the same two failures.
3. **One small trade could make the jump.** The replay fills a bid only at a later trade below its limit. So a fill here needs a second trader to sell below the jump's price, and a lone print that nobody follows buys nothing.

The signal doesn't change: the same series, window, move and price band. The revision doesn't use the split by series and side that the first trial found after its test, where CPI and payrolls yes earned.

## In brief

- **Claim:** After a Kalshi macro price jumps 10c in an hour, a maker's bid for the side that fell beats bills.
- **Rule:** Each hour, in a market's last 30 days, bid for the side that fell 10c or more, at 15c to 85c, for 24 hours with 5% of the bankroll, and hold it.
- **Result:** Sharpe -0.39 and -0.1% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 19.6%; rejected.

## The claim

After the yes price of a Kalshi Fed, CPI or payrolls market moves by 10c or more within one hour, a maker's bid for the side that fell, at its price after the fall, left on the book for up to 24 hours and held to settlement, earns more than the bill rate on the bankroll after Kalshi's maker fee.

## The mechanism

Traders who react to a headline, or to the move itself, take what liquidity a thin book has, and they push the price past the probability that the news supports. The book is then empty on the side that fell. A bid there supplies the liquidity that the late sellers pay for. Those sellers, who chase the jump, lose to the rule. The maker's fee is one-quarter of the taker's fee that the first trial paid.

The main risk is adverse selection. A bid fills only when the price goes on falling through it, so it buys the jumps that continue, which may be the ones that are news. A jump that reverses at once never fills it. `kalshi-dip-bounce` lost 13.9% a dollar on bids at a five-day low for this reason. `kalshi-quiet-dip-maker`, with bids of 24 hours, earned +4.5% a dollar, but its mean position lost. The test is whether the overreaction after a fast jump is larger than that selection.

## The sources

- Sung, McDonald, Johnson, Tai and Cheah (2019), "Improving prediction market forecasts by detecting and correcting possible over-reaction to price movements", European Journal of Operational Research 272(1), 389–405, doi 10.1016/j.ejor.2018.06.024. This is the idea's source, as for the first trial. This thesis read none of its text. It rests on the finding that `kalshi-daily-vwap-reversal` quotes: the relationship "is consistent with participants over-reacting to price movements". Published in 2019. Its sample end is not known here, so none is given. Issue #1743 asks for its review.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: on Kalshi, makers lose far less than takers.
- Bixhili (2026), `docs/literature/kalshi-contract-efficiency.md`: simple contrarian rules lost on Kalshi, before and after costs. This is evidence against the claim. It read daily candles, and it did not test a fade of a jump within the day.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, with their earlier series, as their tickers name them.
- Decision: once an hour, on the hour (UTC), for each market that is open and closes within `days_to_close` = 30 days.
- The jump: the same as `kalshi-hourly-jump-fade`. The last trade must be in the last `fresh` = 1 hour, at the yes price p. The price before, q, is the market's last trade strictly before `fresh` before the decision, and in the last `base` = 24 hours. When p − q is `move` = 0.10 or more, the side is no. When q − p is 0.10 or more, the side is yes. Prices are rounded to the cent first.
- Price band: only a side whose price after the jump is from `low` = 0.15 to `high` = 0.85.
- Entry: a maker's bid for that side at its price after the jump, with `stake` = 5% of the bankroll. It stays on the book for `rest` = 24 hours, or until the market closes when that is sooner. It fills only at later trades in which a taker sold that side below the limit, at the limit, up to each trade's size. Kalshi's maker fee is paid on each fill.
- One position: while a bid is on the book, or once a market has a fill, the replay drops later orders for that market. When a bid ends with no fill, a new jump in the market can place a new one.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day, and the returns are daily.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: more than the first trial's 16% of orders fill, the mean gross exposure is above 1%, and the side bought wins more often than its cost says, so the bankroll earns a little more than bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects the unit over the family's two trials. A loss on each dollar staked would say that a seller who trades through the price after a jump has news, and that adverse selection is larger than the overreaction.

## The test

`scripts/backtest.py kalshi-jump-fade-maker --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXCPI`, `KXPAYROLLS` and `KXFED` markets, from 2 July 2021 to 8 December 2026, deciding each hour. Positions are marked and settled at 00:00 UTC, so the returns are daily (1,986 periods). The data are the stored pull that the earlier Kalshi units read. The rule is `open_familyoffice/strategies/kalshi/trading/kalshi_jump_fade_maker.py`: it takes the first trial's orders and gives each one a maker's limit and an end time. Its tests are in `tests/test_kalshi_jump_fade_maker.py`. The family now has two trials. The record of `kalshi-hourly-jump-fade` was rerun to count both: its deflated Sharpe ratio is now 0.38, and its verdict didn't change.

The count of bids and the split by series and side below came from a script outside the repo. It wrapped the replay's `fill`, and it ran after the test on the same data and run time.

## The result

**Rejected, and the claim is refuted.** The bankroll lost 0.1% a year, against bills' +3.7% a year. Its Sharpe ratio was -0.39, its volatility 8.8% and its drawdown 19.6% (`backtests/kalshi-jump-fade-maker.json`). The deflated Sharpe ratio is 0.12 against the level of 0.95 over 2 trials, and StepM doesn't reject. The mean excess over bills is -0.0093% a day. The mean gross exposure was 0.96%, still just under the harness's least of 1%. Fees were 1.2% of the starting capital. The whole span is after the source's publication in 2019, so the `after the source` check reads the same run: the edge did not hold.

Against the first trial:

| | `kalshi-hourly-jump-fade` | this unit |
| --- | ---: | ---: |
| Orders given | 1,074 | 1,074 |
| Markets bought | 177 | 175 |
| Mean gross exposure | 0.47% | 0.96% |
| Return a year | +3.7% | -0.1% |
| Sharpe ratio | +0.02 | -0.39 |
| Drawdown | 6.2% | 19.6% |
| Return on each dollar staked | +1.3% | -14.5% |

**The change of execution did not bring more fills.** The thesis expected more than 16% of orders to fill, and 16% did. That measure was also a poor one. The replay counts each order that the rule gives, and it drops an order for a market that is already bought or already has a bid. So the first trial's 897 orders without a fill, which the thesis took as missed trades, include orders that were dropped. Here the rule placed 443 bids in 317 markets, and 175 of them filled (40%). The exposure doubled because the stake was 2.5 times larger, not because more markets were bought.

**The larger fills were the wrong ones.** Of the 175 positions, 170 settled. They won 48.2% of the time at a mean cost of 48.4c a contract with the fee, so the side that fell was priced about right. The mean position earned +2.1%, but each dollar staked lost 14.5%. A bid fills in full when many sellers trade through it, and those jumps went on to be right. This is the adverse selection that the thesis named as its main risk. `kalshi-quiet-dip-maker` had the opposite pattern, with large fills better than small ones, so fill size is not a signal to build on.

By series and side (wins are positions that paid anything; the return is on the dollars staked, after fees):

| Series | Side | Settled | Mean cost with fee | Won | Return on each dollar |
| --- | --- | ---: | ---: | ---: | ---: |
| CPI | yes | 36 | 50.4c | 38.9% | -79.1% |
| CPI | no | 57 | 49.2c | 40.4% | -36.5% |
| Payrolls | yes | 32 | 49.5c | 65.6% | +102.2% |
| Payrolls | no | 30 | 43.5c | 60.0% | -29.9% |
| Fed | yes | 5 | 50.5c | 20.0% | -49.8% |
| Fed | no | 10 | 46.7c | 50.0% | +7.7% |

CPI lost 57.3% a dollar over 93 positions. In the first trial, CPI earned on both sides. The same signal on the same markets changed sign when only the execution and the stake changed, which says that the first trial's CPI gain was noise or came from which trades filled it. Payrolls yes earned in both trials, and payrolls also earned in `kalshi-daily-vwap-reversal` and `kalshi-quiet-dip-maker`. All four read the same markets over the same years, so they are not four pieces of evidence. A payrolls rule chosen from this table would be fitted to it. New payrolls releases after December 2026 could test it.

## What it had to do without

- The order book. A bid fills only at a later trade below its limit, because the queue at the limit is unknown. So the replay gives a maker the fills with the most adverse selection, and it misses the jumps that reverse from the limit.
- A way to tell news from order flow. The rule fades a jump on a data release and a jump on one trader's order alike.
- A cancel. A bid stays for its 24 hours, also when news arrives after it is placed.
- A crisis in the sample, and more than 15 settled Fed positions.

## Literature

- Sung et al. (2019) is already issue #1743. Bürgi, Deng and Whelan (2025) and Bixhili (2026) are reviewed in `docs/literature/`. No new source was cited, so no new issue was opened.
