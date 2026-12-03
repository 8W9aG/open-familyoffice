# Buy the late favourite in Polymarket's daily Bitcoin up-or-down markets

Draw `draw-1203110831`: an explore draw for a daily strategy in the prediction markets market. This thesis was written before any test. When it was drawn, the harness had no replay for event contracts (#1496). So the spec, the backtest and the write-up follow on this branch when that replay lands.

## The claim

In Polymarket's daily "Bitcoin Up or Down" markets, the side that leads four hours before resolution wins more often than its price says, when that price is from 80c to 95c. Buy that side as a taker, pay the fee, and hold it to resolution. Then the return on the money staked, after fees, is above the bill rate.

## The mechanism

Each market asks whether Chainlink's BTC/USD TWAP at 12:00 ET on a day is at or above its value at 12:00 ET the day before. Four hours before resolution, most of the day's move is known. So one side usually leads, and the price of the other side is a long shot on a reversal. Buyers who want a small chance of a large payout overpay for long shots: the favourite–longshot bias. In betting markets, Snowberg and Wolfers explain the bias by misperceived probabilities. On Kalshi, Bürgi, Deng and Whelan find it in every category and every year to 2025. The losers are the buyers of the cheap side: traders who bet that Bitcoin turns back in its last hours.

There is a case against it. These markets are liquid, about $67,000 traded on 2 December 2026, and bots that price the remaining move from Bitcoin's volatility may already remove the bias. The rule tests whether a bias is left after the taker fee.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. On Kalshi's contracts from 2021 to April 2025, the return falls as the price falls. Contracts at 10c or less lost over 60%, and takers lost much more than makers. The source gives its sample end as April 2025 and its text date as September 2025, with no day for either. So the spec gives no `source` dates. This rule trades a different venue and a series that started in March 2025, so the whole sample is new to the source.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: the bias in betting markets, explained by misperceived probabilities. It also warns that the bias is not an edge by itself when the take is paid.
- `docs/literature/prediction-market-calibration.md`: prediction markets show the same pattern far from resolution.
- The market's rules, from Polymarket's Gamma API (`series:btc-up-or-down-daily`), read on 2026-12-03.

## The exact rule

- Series: `POLYMARKET-BTC-DAILY`, Polymarket's `btc-up-or-down-daily`. Each market is one day, with the outcomes Up and Down.
- Decision: once a day, `hours_to_close` = 4 hours before the market's end time (16:00 or 17:00 UTC, by US daylight time). Only the market that resolves that day is a candidate, and it is bought at most once.
- Favourite: the price of Up in the last trade before the decision. If it is from `low` = 0.80 to `high` = 0.95, buy Up. If it is from 1 − `high` = 0.05 to 1 − `low` = 0.20, buy Down. Else buy nothing. Above 95c the gain is 5c or less, and one loss takes about 19 gains.
- Stake: `stake` = 5% of the bankroll, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same outcome, up to each trade's size, until the market's end time. Polymarket's economics fee, C × 0.01 × p × (1 − p), is paid on each fill. A haircut for fills that revert on-chain (#1490) applies when the replay gives one.
- Exit: none. Each position is held to resolution, and pays 1 or 0 (or the fraction that Polymarket pays) at the time of UMA's resolution, not the market's end time.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: a win rate a few points above the mean price paid, so a return of a few percent on the money staked after fees. On the bankroll, that is a small excess over bills, with sharp losses on days that Bitcoin turns in its last hours.

The claim is refuted if the win rate is at or below the mean price paid plus the fee, if the mean excess return over bills is at or below 0, or if the harness rejects it.
