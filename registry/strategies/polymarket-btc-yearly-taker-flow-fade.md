## In brief

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

- **Claim:** The family's taker-flow fade earns money on Polymarket's yearly Bitcoin markets, on days far from the close that no member traded.
- **Rule:** In a yearly market more than 30 days from its close, after 85% of a week's 500 or more taker contracts bought one side, buy the other side at 15c to 85c.
- **Result:** +1.5% a year against bills' +4.1% from 2024 to 2026, with a drawdown of 9.3% and −25% on each dollar staked; rejected.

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

## The test

`uv run python scripts/backtest.py polymarket-btc-yearly-taker-flow-fade`, on 16 December 2026, then again with `--family`, which reran the family's other four members. The contract replay ran from 3 October 2024 to 16 December 2026, and decided once a day at 00:00 UTC. The parameters are those of the thesis, with no change after the claim commit.

| Measure | Value |
| --- | --- |
| Verdict | rejected |
| Return a year | +2.3%, against bills' +4.1% |
| Total return | +5.0%, against bills' +9.3% |
| Sharpe ratio over bills | −0.48 |
| Maximum drawdown | 6.7% |
| Deflated Sharpe ratio | 0.03, against the level 0.95, over the family's 5 trials |
| Mean gross exposure | 6.2% |
| Orders filled | 42 of 306, at later trades on the same side; fees 0.03% of the starting capital |
| StepM, excess after costs | failed; mean excess over bills −0.005% a day in the market |

The positions come from a replay of the same rule with each fill kept, as `scripts/taker_flow_fade_study.py` does for the monthly unit. Its run line is equal to the record's.

- **42 positions,** decided from 1 January 2025 to 28 August 2026. The median position was held 80 days to its settlement.
- **24 settled.** 13 of them won: 54%. Together they returned **−25.0% on each dollar staked**, after fees.
- **18 are open,** all in the 2026 event, which closes at 05:00 UTC on 1 January 2027. They hold 41% of the money staked, and the harness marks them at their last trade.

**The thesis did not hold.** The return on the money staked is below 0, and the bankroll earned less than bills. The test is the holdout that the thesis set: none of these trades overlaps a trade of the monthly unit, because each is more than 30 days from its market's close. So the monthly unit's +31% on each dollar staked, on 28 positions, did not repeat on the days that the family never traded.

The rule found three long events, not two:

| Event's close (UTC) | First market opened | Positions | Settled | Won | On each dollar staked |
| --- | --- | --- | --- | --- | --- |
| 31 December 2025, 12:00 | 30 December 2024 | 9 | 9 | 5 | −4.3% |
| 1 January 2026, 05:00 | 8 August 2025 | 2 | 2 | 1 | +1.7% |
| 1 January 2027, 05:00 | 24 November 2025 | 31 | 13 | 7 | −46.4% |

The second is a long event that the research report does not name. Its first three markets opened on 8 August 2025. It closes at the same time as the December 2025 monthly event, so the rule takes the two as one event. Both of its positions are in markets that opened in August and November 2025, more than 30 days before the close, so the rule bought no December monthly market. The 2027 close is the 2026 yearly event, which shares its close with the December 2026 monthly event. Its last position was decided on 28 August 2026, so it bought no December market there either.

A split after the test, which is descriptive and not a trial: the 12 positions that bought yes (after a week of takers buying no) won 9 times and returned +27% on each dollar staked. The 12 that bought no won 4 times and returned −44%. In this sample, a week of takers buying yes on a strike far from its close was informed: Bitcoin then went on to touch the strike more often than the price said. With 12 positions on each side, from three events on one path of Bitcoin, this is a question for a new trial, not a finding.

The family now has five trials, so the `--family` rerun lowered each earlier member's deflated Sharpe ratio, and no verdict changed. `polymarket-btc-monthly-taker-flow-fade` fell from 0.871 to 0.736, `kalshi-taker-flow-fade` from 0.222 to 0.068, `kalshi-taker-flow-fade-favourite` from 0.483 to 0.289 and `kalshi-taker-flow-fade-maker` from 0.172 to 0.041. All stay rejected.

The split at the report's `sample_end`, 15 December 2026, leaves one day after it, too short to judge.

## What it had to do without

- **Strikes and directions.** A market's id names no strike, so the rule can't tell a "reach" strike from a "dip to" strike, or how far a strike is from Bitcoin's price. The side split above may be a split by direction in disguise.
- **An event id.** The data give no event, so the rule groups markets by their close time. That works here, but a monthly and a long event that close at one time can't be told apart in the last month.
- **The order book.** Fills are only at later taker trades on the same side, so 264 of the 306 orders were repeats on later days or never filled.
- **A short sample.** Three long events on one path of Bitcoin, with 24 settled positions. The positions within an event share Bitcoin's path, so they are not independent tests.

## The literature

The thesis rests on `docs/literature/kalshi-makers-takers.md`, which the repo has reviewed, and on the research report `docs/tickers/POLYMARKET-BTC-MONTHLY.md`. This unattended run searched no new source, so it opened no literature issue.
