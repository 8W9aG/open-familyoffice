# Buy the side of Polymarket's daily Bitcoin market that Bitcoin's last week moved toward

Draw `draw-1209115242`: an explore draw for a daily strategy in the prediction markets market. Its first suggestion, `POLYMARKET-US-ELECTIONS`, comes from the `polymarket-prices` dataset. That dataset has prices but no trades, so the contract replay can't fill an order on it (`event_contracts.DATASETS` holds only `kalshi` and `polymarket`). `draw-1209052249` skipped it for the same reason. So this unit takes `POLYMARKET-BTC-DAILY`, whose markets last a day and fit the daily horizon. It reads Bitcoin's own daily closes from Coinbase as its signal. The `wanted` list of `polymarket-btc-weekly-momentum` asks for this signal: "Bitcoin's own return over the week at each decision". This thesis was written before any test. I didn't read the markets' prices or outcomes before I wrote it.

## In brief

- **Claim:** After Bitcoin moves 5% or more in a week, the side of the next daily Polymarket Bitcoin market in that direction wins more often than its price says.
- **Rule:** Each day at 00:00 UTC, after a week's move of 5% or more, buy that side of the market that closes that day when it costs 30c to 70c, with 5% of the bankroll, as a taker.
- **Result:** Sharpe −0.40 and −21.3% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 39.1%; rejected.

## The claim

After Bitcoin rises 5% or more over a week, the Up side of the next daily Polymarket market wins more often than its price says. After a fall of 5% or more, the Down side does. So buy the side that the week's move favours, as a taker who pays Polymarket's fee, and hold it to resolution. The return on the money staked, after fees, is above 0, and the bankroll earns more than bills.

## The mechanism

- **Why the move should continue.** Liu and Tsyvinski (2021) find "a strong time-series momentum effect" in cryptocurrency returns: a past return predicts later returns in the same direction. A daily market asks only the sign of Bitcoin's next 24 hours, noon to noon in New York. If a week's move continues, it tilts that sign.
- **Who loses.** The trader who prices the day's market as if Bitcoin were a random walk, from the move so far in the day only. That is the model of `polymarket-btc-daily-fair-value`, and the last price scored better than it there, so the crowd does price like that or better. This rule asks whether the crowd also prices the week before. Retail bettors in a market that runs every day may also lean against a trend, and buy the reversal after a big week.
- **Why it might fail.** The momentum that Liu and Tsyvinski find is in data that ended by 2018, mostly at a weekly horizon, and it may have faded since Bitcoin's futures and funds matured. A day's sign is noisy: even a real drift of some tenths of a percent a day moves the chance of Up by a few points only, and the taker's fee and spread cost about as much. `polymarket-btc-weekly-momentum`, which followed a week's move in the price of the monthly markets' contracts, was rejected. Takers lose to makers on average (Bürgi, Deng and Whelan, 2025), and this rule takes.

## The sources

- Liu, Y. and Tsyvinski, A. (2021), "Risks and Returns of Cryptocurrency", *Review of Financial Studies* 34(6), 2689–2727, first issued as NBER Working Paper 24877, which NBER dates August 2018 with no day. I tried to read the working paper for its sample end and its horizons on 2026-12-09, but nber.org returned 502 errors. So this unit gives no sample end, and it rests only on the abstract's claim of time-series momentum, as `polymarket-btc-weekly-momentum` does. The spec gives the year 2018 as the publication. The series starts in 2025, so all of the backtest is after the source. Open issue #1158 asks for its review.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on average, so any edge here must pay a taker's fee.
- The repo's own tests of this series: `polymarket-btc-daily-favourites` (rejected, with favourites winning 2.9 points more often than their price), `polymarket-btc-daily-fair-value` (rejected) and `polymarket-btc-monday-up` (rejected). This unit uses another signal, Bitcoin's past week, so it is a new unit and not a revision of any of them.

## The exact rule

- Series: Polymarket's `btc-up-or-down-daily`. Each market asks whether Bitcoin's price (Binance's BTC/USDT) at noon New York time is above its price at noon the day before. The first outcome is Up.
- Signal: Coinbase's daily BTC-USD closes (`coinbase-exchange`), as known at the decision. Each daily bar is known a day after its start, so at 00:00 UTC on day D the last close is that of day D − 1.
- Decision: once a day at 00:00 UTC. The rule takes the log return from the close of day D − 1 − `lookback` to the close of day D − 1, with `lookback` = 7 days. When either close is missing, it buys nothing.
- Side: after a log return of `move` = +0.05 or more, Up. After −0.05 or less, Down. Else nothing. A week's move under 5% is less than about two thirds of Bitcoin's weekly standard deviation, and I read it as noise. The threshold is fixed here and not tuned.
- Market: the open market that closes on day D, about 16 hours later. The side's last traded price must be from `low` = 0.30 to `high` = 0.70. Outside that band, the day's move since noon has already decided much of the market, and the week's drift can add little. Each market is bought at most once.
- Stake: `stake` = 5% of the bankroll per market, at the decision. There is one market a day.
- Fill: as a taker, only at the prices of later trades in which a taker bought the same side, up to each trade's size less the on-chain revert haircut, within one day. Polymarket's taker fee for crypto markets is paid on each fill (`polymarket-economics` in `costs.py`).
- Exit: none. Each contract is held to its resolution.
- Idle cash earns the bill rate. The benchmark is cash.
- Code: `open_familyoffice/strategies/polymarket/polymarket_btc_daily_week_momentum.py`.

## The result expected, and what refutes it

- **Expected:** the side bought wins more often than its mean fill price, by more than the fee. Then the return on the money staked is above 0, and the Sharpe is above bills'.
- **Refuted:** the side bought wins no more often than its fill price says, or the return on the money staked is 0 or less after fees. Then the verdict label is not `candidate`. A side that wins less often than its price would also show that the crowd overreacts to a week's trend, or that the trend reversed in this sample.

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-week-momentum` replayed the rule on the 630 days from 2025-03-16 to 2026-12-05, with one trial. It placed 131 orders, and 130 of them filled at later trades. The fees were 2.47% of the starting capital.

## The result

The verdict is **rejected**. The bankroll lost 21.3% a year, against bills' 4.0% a year, with a Sharpe of −0.40, a Sortino of −0.59 and a drawdown of 39.1%. The deflated Sharpe ratio (0.30), StepM, the excess after costs and tax, the crisis windows and the after-the-source check all failed. The position check also failed, for the reason that `polymarket-btc-daily-favourites` gives: each position opens after 00:00 UTC and settles at noon New York time on the same day, so the daily marks almost never see it.

The sides bought won as often as their price said, and no more. From the replay's own orders, at the last price before each decision:

| | Bets | Mean price | Won |
|---|---|---|---|
| All | 130 | 51.3c | 50.8% |
| Up, after a rise | 61 | 52.9c | 45.9% |
| Down, after a fall | 69 | 49.9c | 55.1% |

At the fills, after the fee, the 130 positions lost 5.0% a dollar staked on the mean, and 66 of them won. The standard deviation was 103% a dollar, so the t-statistic is −0.56.

After a week's move of 10% or more, 38 bets at a mean price of 53.9c won 63.2% of the time. After a move from 5% to 10%, 92 bets at 50.3c won 45.7%. I found that split after the test, so it isn't evidence. A rule on the larger moves would be a new trial in this family, and 38 bets in 21 months are too few to test it.

**The thesis is refuted.** The side that the week's move favoured won no more often than its price, and the return on the money staked was below 0 after the fee.

**After the source.** The spec gives Liu and Tsyvinski's NBER year, 2018, as the publication, so all of the backtest is after the source. Over these 21 months, a week's move in Bitcoin did not tilt the next day's sign by more than Polymarket's price already did.

## What it did without

- **The source's own horizons.** nber.org returned errors, so the rule's 7-day lookback and 5% threshold are my choices, not the paper's.
- **No order book.** The rule reads the last trade before 00:00 UTC, which can be some hours old overnight. It fills at later trades in which a taker bought the same side, not at the ask at the decision.
- **Coinbase in place of Binance.** The markets resolve on Binance's BTC/USDT. Over a week, the two venues' returns differ by much less than the 5% threshold, so this matters little for the signal.
- **A short sample.** The series has 21 months of markets, so 130 bets.

## Wanted

None. The order book that the other units of this series want would not change a result whose sides won only as often as their price.

## Literature issues

None opened. Liu and Tsyvinski (2021) is open as #1158, and Bürgi, Deng and Whelan (2025) is reviewed in `docs/literature/kalshi-makers-takers.md`.
