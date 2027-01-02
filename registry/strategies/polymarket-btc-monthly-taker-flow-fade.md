# Fade a week of one-sided taker buying in Polymarket's monthly Bitcoin hit-price markets

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1204122459`: an explore draw for a monthly strategy in the prediction markets market. Its suggestions put `POLYMARKET-US-ELECTIONS` first, because no strategy trades it yet. That ticker comes from the `polymarket-prices` dataset, a price history with no size and no side. The contract replay can't fill an order on it (`open_familyoffice/data/markets/polymarket_prices.py`), and a fill at a price with no size would be a guess. So this unit takes the next suggestion with trades: `POLYMARKET-BTC-MONTHLY`, Polymarket's monthly Bitcoin hit-price markets. Its trades give each taker's side. No strategy has read that side on Polymarket yet. This thesis was written before any test.

## In brief

- **Claim:** In Polymarket's monthly Bitcoin markets, the side that takers crowd into for a week is too dear.
- **Rule:** In a market's last 30 days, after 85% of a week's 500 or more taker contracts bought one side, buy the other side at 15c to 85c with 2% of the bankroll.
- **Result:** Sharpe +1.40 and +16.7% a year, against bills' +4.1% a year, from 2024 to 2026, with a drawdown of 4.7%; rejected.

## The claim

In Polymarket's monthly Bitcoin hit-price markets, the side that takers crowd into over a week is too dear. So when 85% or more of a week's taker contracts bought one side of a strike, buy the other side, as a taker who pays Polymarket's fee, and hold it to resolution. The return on the money staked, after fees, is above 0, and the bankroll earns more than bills.

## The mechanism

Each market is one strike of a ladder, such as "Will Bitcoin reach $150,000 in March?". It resolves yes when Binance's BTC/USDT one-minute candle touches the strike in the month. So each one is a one-touch barrier option on Bitcoin, sold as a binary contract.

- **Who loses.** Bürgi, Deng and Whelan (2025) find that on Kalshi, takers lose much more than makers. A taker pays the spread and the fee to get a position now. When most takers buy one side for a week, they push its price above what its chance is worth, and the makers who sell it to them earn the premium. Crypto traders chase Bitcoin's moves, so after a rally they buy yes on upside strikes, and after a fall they buy yes on the "dip to" strikes. This rule buys the side that they sell into, at the price that they moved.
- **Why it might fail.** Bitcoin trades all day, every day, on venues much deeper than Polymarket. So a taker who buys a strike after Bitcoin moves may be informed: the quotes on Polymarket are stale, and the taker takes them. Then the side that takers bought is the cheap side, not the dear one, and fading it loses. The repo's Kalshi rule found the same on payrolls, where the side the takers bought won. A barrier contract also moves sharply as Bitcoin nears its strike, so a week of one-sided flow may be the market's correct move toward 0 or 1.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. On Kalshi's contracts from 2021 to April 2025, takers lost much more than makers. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates. Most of the Polymarket series' months are after April 2025, and the write-up reports that span by hand.
- The repo's `kalshi-taker-flow-fade` ran this rule, with these parameters, on Kalshi's Fed, CPI and payrolls markets. It was rejected: Sharpe +0.40 and +5.4% a year against bills' +3.7%, from 2021 to 2026. Those markets settle on a macro release that most traders read the same forecast of. This market settles on a crypto price that moves all day. So this is a test of the rule on another venue and another crowd, not a revision of that unit. Since #2596 the two units are one family, so that the DSR counts both trials of the rule and its parameters.
- `polymarket-btc-monthly-favourites` traded this series and was rejected. Its favourites lost on the downside strikes, where Bitcoin fell further than the market priced. That unit read the price only. This one reads the takers' side.

## The exact rule

- Series: Polymarket's `bitcoin-hit-price-monthly`, each market one strike of one month's "What price will Bitcoin hit" event.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Flow: over the market's trades in the last `lookback` = 7 days, add the contracts that takers bought on each side: Y on yes and N on no. A taker who sold the second outcome bought the first.
- Signal: with Y + N of at least `min_volume` = 500 contracts, the imbalance is (Y − N) / (Y + N). At `imbalance` = 0.7 or more (85% on yes), buy no. At −0.7 or less (85% on no), buy yes.
- Band: trade only when the last traded yes price is from `low` = 15c to `high` = 85c.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size less the on-chain revert haircut, within one day. Polymarket's crypto taker fee, 0.01 × C × p × (1 − p), is paid on each fill (`polymarket-economics` in `costs.py`).
- Exit: none. Each contract is held to its resolution.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

These are the parameters of `kalshi-taker-flow-fade`, fixed in advance and not tuned here.

## The result expected, and what refutes it

Expected: the faded side wins more often than its mean cost, so the return on each dollar staked is above 0 after fees, and the bankroll beats bills. I expect a weak result: Bitcoin's moves make much of the flow informed.

The claim is refuted if the return on the money staked is at or below 0, if the mean excess return over bills is at or below 0, or if the harness rejects it.

## The test

The series was already on this machine from `polymarket-btc-monthly-favourites`: 644 markets from 1 October 2024 to 4 December 2026. A module of two lines, `open_familyoffice/strategies/polymarket/trading/polymarket_btc_monthly_taker_flow_fade.py`, takes the `step` of `kalshi_taker_flow_fade`. `scripts/backtest.py polymarket-btc-monthly-taker-flow-fade` ran the rule once through the contract replay, with the parameters in the thesis. No parameter was tried twice.

## The result

**Paper trade.** The bankroll earned +14.0% a year from 3 October 2024 to 4 December 2026, against bills' +4.1% a year, with a Sharpe ratio of +1.24 and a drawdown of 4.7% (`backtests/polymarket-btc-monthly-taker-flow-fade.json`). The deflated Sharpe ratio is 0.975 against the level of 0.95, over 1 trial. StepM rejects a zero alpha, and the mean excess over bills is above 0. 29 of 37 orders filled at later trades. Fees were 0.28% of the starting capital. The mean gross exposure was 1.46%, just above the harness's least of 1%.

**The thesis held, on a small sample.** A replay of the same fills to 00:00 UTC on 4 December gives 28 positions that resolved. 19 of them won, and together they made +31% on each dollar staked. The table below finds each position's price at its first later fill on the same side, with the fee. So its figures are close to the replay's, not equal to them.

| Positions | Count | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| All | 28 | 53.4c | 67.9% | +27.0% |
| Bought no (takers had bought yes) | 17 | 57.8c | 76.5% | +32.3% |
| Bought yes (takers had bought no) | 11 | 46.8c | 54.5% | +16.7% |
| Before May 2025 | 6 | 39.5c | 66.7% | +68.6% |
| From May 2025 | 22 | 57.2c | 68.2% | +19.1% |
| Without the 4 best positions | 24 | 57.4c | 62.5% | +8.8% |

The fears of the thesis did not show in this sample. If the takers had been informed by Bitcoin's moves, the side they bought would have won, and fading it would have lost. Instead, the side they crowded into lost two times in three. Both sides of the rule earned, and so did both spans. The 4 best positions were bought at 22c to 37c and won, and they gave most of the return. Without them, the other 24 still made +8.8% on each dollar.

**But 28 positions is few.** The rule trades about once a month. A run of five losses at 50c would take away much of the result, and the binomial error on 19 wins in 28 is about 9 points. So the verdict is a reason to paper trade the rule, not proof of an edge.

**After the source.** The source's sample ends in April 2025, and the spec gives no source dates, as the thesis says. From May 2025, 22 positions made about +19% on each dollar. So the edge held after the source's date, on this small sample.

**The trial count.** The DSR counts 1 trial, because this unit is a family of its own. Its rule and parameters came from `kalshi-taker-flow-fade` without change, and were not tuned on this series. But that unit's rejection on Kalshi is the context: the same rule earned little there, and the difference may be the venue, or chance. Since #2596, the strategy names `kalshi-taker-flow-fade` as its family, so the DSR counts both units. On the rerun of 2026-12-11 it is 0.952 over 2 trials, and the verdict stays a paper trade by 0.002. With the Kalshi unit's whole span from 2021, in place of this unit's days, it would be 0.930. With the 14 grid runs counted as trials, it would be 0.879 ([the paper's addendum](../../papers/polymarket-btc-monthly-taker-flow-fade/README.md#addenda)).

**2026-12-12: the verdict is now rejected.** `kalshi-taker-flow-fade-maker` (draw-1212032227) is a third trial in this family. It bids as a maker against the same flow on Kalshi, and it was rejected. On the rerun of 2026-12-12 (3 October 2024 to 12 December 2026), the DSR is 0.919 over 3 trials, under the level of 0.95. The returns did not change: Sharpe +1.24 and +14.0% a year. StepM still rejects a zero alpha. Only the trial count changed the verdict, from paper trade to rejected. The text above describes the records that it read.

## What it had to do without

- **Quotes.** There is no historical order book, so the rule reads the last trade and fills only at later trades in which a taker bought the same side, within one day. 8 of 37 orders did not fill. The side this rule buys is the side that takers were not buying, so its fills are the scarce ones.
- **Bitcoin's price.** The contract replay gives the rule only the contracts' trades. So it can't tell flow that follows a move in Bitcoin, which may be informed, from flow that doesn't.
- **A short sample.** 26 months and 28 positions. The sample has no crisis window that the harness knows.
- **The fee.** The replay charges Polymarket's crypto fee of today on every fill. Polymarket charged no fee on most markets for much of the sample.

The spec's `wanted` lists the order book and Bitcoin's minute bars.

## The literature

The thesis cites only sources that `docs/literature/` already covers (`kalshi-makers-takers.md`). No new source was read, so no literature issue was opened.

## Note, 2026-12-24: the later reruns missed two weeks of trades

The reruns of 11, 12 and 18 December read a copy of Polymarket's data that ended on 4 December 2026 (#4044). On complete data to 18 December, the return is +16.7% a year with a Sharpe ratio of +1.40 and a drawdown of 4.7%. The rule won 20 of 29 settled positions. StepM and the excess check now pass, but the DSR is 0.755 over the family's seven trials, against the level of 0.95. The verdict stays "rejected". Alone, as one trial, the DSR would be 0.981. The addendum of 2026-12-24 in [the paper](../../papers/polymarket-btc-monthly-taker-flow-fade/README.md) gives the rest.
