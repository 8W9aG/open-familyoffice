## The claim

When a strike of Polymarket's monthly Bitcoin hit-price markets moves 15c or more in one week, its price has not moved far enough. Cryptocurrency returns have time-series momentum, and a touch contract's price follows Bitcoin's. So buy the side that the week's move favours, as a taker who pays the fee, and hold it to resolution. The return on the money staked, after Polymarket's fee, is above the bill rate.

## The mechanism

Each market is one strike of a ladder: "Will Bitcoin reach $150,000 in March?" or "Will Bitcoin dip to $70,000 in March?". It resolves yes when Binance's BTC/USDT one-minute candle touches the strike in the month. So each one is a one-touch barrier option on Bitcoin, and its price moves with Bitcoin's price and with the time left.

- **Why the move should continue.** Liu and Tsyvinski (2021) find "a strong time-series momentum effect" in cryptocurrency returns: a past return predicts later returns in the same direction. A trader who prices a touch contract as if Bitcoin were a random walk prices the strikes in the direction of a recent move too low, and those against it too high. A week in which a strike's price rises 15c is mostly a week in which Bitcoin moved toward that strike. If the move continues, the touch is more likely than the price says.
- **Why the price may also underreact on its own.** Ottaviani and Sørensen (2015) show that a binary market's price underreacts to news when each trader can invest only a bounded amount, so the price keeps moving the same way at first. Polymarket's traders are mostly retail with small bankrolls.
- **Who loses.** The traders who keep the other side after the move: the seller of a strike that Bitcoin moved toward, who reads the touch as no more likely than before, and the buyer of a long shot that the move went against.
- **Why it might fail.** Polymarket's prices may already price momentum, or overreact to a week's move, as Kalshi's Fed, CPI and payrolls prices did in `kalshi-daily-reversal`. The momentum that Liu and Tsyvinski find is in data that ended by 2018, and it may have faded since crypto funds and futures matured. Bitcoin's moves come in bursts, so the positions' outcomes are correlated within a month. Takers also lose to makers on average (Bürgi, Deng and Whelan, 2025), and this rule takes.

## The sources

- Liu, Y. and Tsyvinski, A. (2021), "Risks and Returns of Cryptocurrency", *Review of Financial Studies* 34(6), 2689–2727. The paper's readable pages do not state its sample end, so the spec gives none. It was first issued as NBER Working Paper 24877, which NBER dates "August 2018", with no day, so the spec gives the year 2018 as its publication. Its abstract states: "there is a strong time-series momentum effect and that proxies for investor attention strongly forecast cryptocurrency returns". The full text is paywalled, so this unit does not rest on the horizons that the paper tests. The series starts in October 2024, so all of the backtest is after the source. The open issue #1158 asks for its review.
- Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. It is a model with no data sample. It is the source of `kalshi-momentum`, whose rule this unit uses on another venue.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on average, so any edge here must pay a taker's fee.
- The repo's Kalshi momentum rules (`kalshi-momentum`, `kalshi-weekly-vwap-momentum`, `kalshi-far-momentum`) were all rejected, with a return a little above bills. Those markets are macro releases, where news comes in one print. This market is a barrier on a traded asset whose own returns have momentum in the main source, so it is a test of the rule where a second cause of momentum exists. It is not a revision of those units: it is another venue, another crowd and another mechanism.

## The exact rule

- Series: Polymarket's `bitcoin-hit-price-monthly` (ticker `POLYMARKET-BTC-MONTHLY`), each market one strike of one month's "What price will Bitcoin hit" event.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 31 days, so all of a monthly market's life. Each market is bought at most once.
- Move: p is the last traded yes price before the decision, and p0 is the last traded yes price at or before `lookback` = 7 days earlier. A market with no trade by then is skipped. A market whose last trade is more than `fresh` = 1 day old is skipped, so a stale price is not read as a move.
- Side: if p − p0 ≥ `move` = 0.15 and p ≤ `cap` = 0.85, buy yes. If p0 − p ≥ `move` and p ≥ 1 − `cap` = 0.15, buy no. Else buy nothing.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Parameters: those of `kalshi-momentum`, with `days_to_close` set to the month that each market lasts, fixed before the test and not tuned. The step is `kalshi-momentum`'s.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size less the on-chain revert haircut, within one day. Polymarket's taker fee for crypto markets is paid on each fill (`polymarket-economics` in `costs.py`).
- Exit: none. Each contract is held to its resolution.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: the side that a week's large move favours wins more often than its price says, by enough to pay the taker's fee, so the bankroll earns a little above bills.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. A loss on each dollar staked would point the other way: Polymarket's Bitcoin traders overreact to a week's move.
