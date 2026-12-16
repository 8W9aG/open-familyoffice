## The claim

The rule of `polymarket-btc-monthly-taker-flow-fade` earns money on trades it never saw. In Polymarket's yearly Bitcoin hit-price events, for 2025 and 2026, while a market is more than 30 days from its close, the side that takers crowd into for a week is too dear. So the same flow rule, with the same parameters, buys the other side as a taker and holds it to resolution. The return on the money staked, after fees, is above 0.

## The mechanism

- **Why it should earn money.** Bürgi, Deng and Whelan (2025) find that on Kalshi, takers lose much more than makers: −31.46% after fees against −11.99% (`docs/literature/kalshi-makers-takers.md`). A week in which 85% or more of the takers' contracts bought one side is a week of one-sided demand. If that demand is not informed, the price is pushed past the fair chance, and the other side is cheap.
- **Who loses.** The takers who crowd into one side of a strike for a week, often after a move in Bitcoin, and pay for it.
- **Why a holdout.** The family `kalshi-taker-flow-fade` has four trials, on Kalshi's macro series and on Polymarket's monthly Bitcoin events. Its best member, `polymarket-btc-monthly-taker-flow-fade`, earned +14.0% a year with a drawdown of 4.7%, but its deflated Sharpe ratio over the family was under 0.95, so it was rejected. Its parameters were set on those markets. The monthly unit reads every market of the series, so it traded the yearly markets too, but only in their last 30 days (each December). No member of the family traded a yearly market more than 30 days from its close. So those days are data that the family's choices never saw as trades, and a test of the same flow rule on them is a fair out-of-sample check of the rule. The report's idea was to run the rule unchanged on the yearly events. This unit moves its window to the days that the monthly unit did not trade, so its trades do not overlap the monthly unit's.
- **Why it might fail.** A yearly market's flow is not the same as a monthly market's. Far from the close, a price moves slowly with the chance of a touch, and a week of one-sided flow can follow a real move in Bitcoin, which is information and not noise. The flow in the yearly markets can be more informed, because larger traders hold them. Money is locked up for months, so the return on the money staked must beat bills over a long hold. And the test has two events, so its positions are few and they share one path of Bitcoin.

## The sources

- The research report on `POLYMARKET-BTC-MONTHLY`, section 8, "The yearly events as a holdout" (`docs/tickers/POLYMARKET-BTC-MONTHLY.md`, `data_through: 2026-12-15`). The idea comes from a read of the full history, so it carries hindsight, and this unit counts as a trial in the family. The spec's `source` sets `sample_end: 2026-12-15`.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD working paper WP25/19 (`docs/literature/kalshi-makers-takers.md`). Its data run to April 2025, and its text is dated September 2025. It is the source of the family, not of this holdout.
- The write-up and paper of `polymarket-btc-monthly-taker-flow-fade` (`papers/polymarket-btc-monthly-taker-flow-fade/README.md`).

## What the dependency graph says

The dependency graph has no edge to or from `POLYMARKET-BTC-MONTHLY`, because the series has no price (section 4 of its report, `registry/graphs/all.json`). This rule uses no graph edge.

## The exact rule

- Series: Polymarket's `bitcoin-hit-price-monthly`. It holds one event a month and one event for each of 2025 and 2026. Each event is a set of markets, one for each strike.
- Which markets: only the markets of the yearly events. The data have no event id, so the rule finds an event by its close time: the markets that close at one time are one event. An event is yearly when its first market opened more than `min_event_days` = 90 days before its close. A monthly event opens about 30 days before it closes, and a yearly event about 365 days.
- Decision: once a day, for each open yearly market that closes more than `min_days_to_close` = 30 days later. These are the days that the monthly unit's `days_to_close` = 30 left out.
- Flow: the contracts that takers bought on each side over the last `lookback` = 7 days. With at least `min_volume` = 500 contracts, when `imbalance` = 70% or more of the flow (that is, 85% or more of the contracts) bought one side, buy the other side.
- Band: only when the last traded yes price is from `low` = 15c to `high` = 85c.
- Stake: `stake` = 2% of the bankroll per market. Each market is bought at most once.
- Fill: as a taker, by the contract replay, at the prices of later trades on the same side, less the on-chain revert haircut. Polymarket's taker fee is paid on each fill (`polymarket-economics`).
- Exit: none. Each contract is held to its resolution. Idle cash earns the bill rate. The benchmark is cash.

The flow, band and stake parameters are the monthly unit's, with no change. `min_event_days` only picks the events, and any value from 35 to 300 days picks the same ones. `min_days_to_close` is the monthly unit's `days_to_close`, used as a lower bound so that the two units' trades do not overlap.

## The result expected, and what refutes it

Expected: few positions, perhaps 10 to 30, because there are two events with 10 to 30 strikes each, and each market is bought at most once. The 2026 event closes on 31 December 2026, so its markets that Bitcoin has not touched are not settled yet, and the harness marks them at their last price. If the rule is right, the return on the money staked is above 0 after fees.

The claim is refuted if the return on the money staked after fees is at or below 0, or if the harness rejects it. Fewer than 10 settled positions would leave the test without power, and the write-up will say so whatever the sign.
