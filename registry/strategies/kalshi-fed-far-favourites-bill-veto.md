# Buy the favourite side of Kalshi's Fed decision markets one to four months out, unless a month's bill move is against it

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

## In brief

- **Claim:** Far from expiry, Kalshi's Fed favourites beat bills once the favourites that a month's bill-yield move opposes are skipped.
- **Rule:** From 120 to 30 days out, buy yes at 75c to 95c or no at 5c to 25c with 2%, unless DTB3 moved 0.15 points against it in 28 days.
- **Result:** Sharpe +0.53 and +4.7% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 2.0%; rejected.

## The claim

Far from expiry, Kalshi's Fed rate decision markets underprice the favourite side, because buyers won't lock up money for months (Page and Clemen 2013). But a favourite can also be cheap because it is wrong: the market is slow to price a change in the rate path that the Treasury bill market already shows. Buy the favourite side of each Fed market from 120 to 30 days before it closes, as `kalshi-fed-long-dated-favourites` does, but skip a favourite when the 3-month Treasury bill yield moved against it by 15 basis points or more over the last 28 days. The return on the bankroll, after Kalshi's fee and with the money tied up for one to four months, is above the bill rate.

## What this revision addresses

This is a new trial in the `kalshi-fed-far-favourites` family. The family has four trials, all rejected:

- `kalshi-fed-far-favourites` (30 to 100 days, 80c to 95c): Sharpe +0.01. Its write-up found that 10 of the rule's 15 losses were in 2022, on the no side of a threshold that the Fed then passed. In those months the favourite was the bet against more hikes, and the bill market was rising.
- `kalshi-fed-long-dated-favourites` (30 to 120 days, 75c to 95c): Sharpe +0.35, deflated Sharpe ratio 0.694. Positive in sign, too small for its noise.
- `kalshi-fed-favourites-maker` (the same as a maker): Sharpe −0.48. The maker's bids were adversely selected.
- `kalshi-fed-resting-far-favourites` (the same, with resting taker orders): Sharpe −0.01, drawdown 17.1%. More fills bought more of the losing favourites.

So more fills did not help, and the losses came from favourites that bet against a rate move that was under way. This revision keeps the long-dated unit's window, band, stake and one-day taker orders, and removes the favourites that the bill market contradicts. It is fitted to what the earlier trials found, which is hindsight about 2022: its result in 2022 is in sample by construction. The deflated Sharpe ratio counts it as the family's fifth trial, and the write-up reports 2023 to 2026 apart from 2022.

## The mechanism

A Fed market's favourite far from the meeting earns a premium for the lock-up of money (Page and Clemen 2013). The premium is small, a few percent over months, so one surprise in the rate path removes a year of it. Such surprises are not random with respect to the bill market. The 3-month bill yield prices the expected policy rate over the next three months, and it is traded by professionals with large size. When it rises by 15 basis points in four weeks, the market expects more hikes than it did. A Kalshi favourite that bets against hikes then (a no on "above X" while the bill yield rises) carries a real risk, not only a lock-up premium. The veto removes those positions and keeps the ones where the lock-up premium is the only reason for the low price.

Who loses: the buyers of the longshot side of the kept markets, as in the family's thesis. The veto doesn't add a new counterparty. It avoids the trades where the favourite's seller was right.

## The sources

- Page and Clemen (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", *The Economic Journal* 123(568), reviewed in `docs/literature/prediction-market-calibration.md`. Prices far from expiry are pulled toward 50c, so favourites are underpriced, and the bias grows with the time to expiry. The source states its issue as May 2013 and no last day of its data, so the spec gives `published: 2013` and no `sample_end`, as `kalshi-fed-long-dated-favourites` does. All of Kalshi's data, from 2021, is after it.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: the favourite–longshot bias on Kalshi.
- `kalshi-fed-far-favourites`'s write-up: the 2022 losses on the no side against hikes.
- `kalshi-fed-bill-lead`: the 28-day, 15-basis-point DTB3 move, which this rule uses as is. That unit bought the side that the move favours at 15c to 85c and was rejected (Sharpe +0.01). Here the move is not a signal to buy, only a veto on the favourite. Its `lookback` and `move` are not changed, so no new parameter is searched.
- The research report on `KALSHI-FED` (`docs/tickers/KALSHI-FED.md`, `data_through: 2026-12-14`), section 8, has a related idea: bet with a new hiking phase, not against it. This rule does not take that idea's rule. It rests on the family's write-up above, which the report cites too.

## What the dependency graph says

The dependency graph has no edge to or from `KALSHI-FED`, because the series has no price (`docs/tickers/KALSHI-FED.md`, section 4). So the rule uses no edge. The link from the bill yield to the Fed markets is the economic one in the mechanism, not a graph edge.

## The exact rule

- Series: Kalshi's `KXFED` and its earlier `FED-` markets. Each market is one threshold for one meeting, such as "the upper bound is above 4.25% after the March meeting".
- Decision: once a day at 00:00 UTC, for each market that is open, has a threshold in its id, and closes from `min_days_to_close` = 30 to `days_to_close` = 120 days later. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. From `low` = 0.75 to `high` = 0.95, the side is yes. From 0.05 to 0.25, the side is no. Else nothing.
- Veto: read FRED's DTB3 as known at the decision, and its change over `lookback` = 28 days. Skip a yes when the change is −`move` = −0.15 points or less. Skip a no when the change is +0.15 points or more. When the change is unknown, nothing is vetoed.
- Stake: `stake` = 2% of the bankroll per market.
- Fill: as a taker, at later trades in which a taker bought the same side, within one day, with Kalshi's taker fee.
- Exit: none. Each contract is held to its settlement. Idle cash earns the bill rate.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: fewer positions than `kalshi-fed-long-dated-favourites`, mostly fewer no positions in 2022, and a Sharpe ratio above its +0.35, with a smaller drawdown. In 2023 to 2026, where the veto is not fitted, the excess over bills is above 0.

Refuted if the mean excess return over bills is at or below 0, if the harness rejects it, or if the gain over `kalshi-fed-long-dated-favourites` comes from 2022 alone.

## The test

`scripts/backtest.py kalshi-fed-far-favourites-bill-veto --family` replayed the rule on every `KXFED` and `FED-` market from 4 July 2021 to 18 December 2026, 1,994 daily periods, with `open_familyoffice/betting/event_replay.py`. The step is `open_familyoffice/strategies/kalshi/fed/kalshi_fed_far_favourites_bill_veto.py`. It takes the family's `step` with this spec's parameters and removes the orders that the DTB3 move opposes. `lookback` and `move` are `kalshi-fed-bill-lead`'s, not tuned. It ran once.

The family now has five trials, and the run refreshed each member's record to count them. No member's verdict changed. On the newer data the long-dated unit made +4.5% a year with a Sharpe of +0.37, and the root unit a Sharpe of +0.05.

## The result

**Rejected.** The rule made +4.7% a year against bills' +3.7% a year, with a Sharpe ratio of +0.53, a volatility of 2.1% a year and a largest drawdown of 2.0%. The mean excess over bills was +0.0025% a day, so the excess check passed. But the deflated Sharpe ratio was 0.523 over the family's 5 trials, under the level of 0.95, and StepM did not reject a zero alpha at a family-wise error of 10%.

Of 10,195 daily orders, 243 filled at a later taker trade on the same side within a day, against 262 of 11,772 for `kalshi-fed-long-dated-favourites`. Kalshi's fees came to 1.00% of the starting capital. The mean gross exposure was 4.8%.

The thesis asked where the gain over the long-dated unit comes from. Compounded from the record's daily returns:

| Span | This rule | `kalshi-fed-long-dated-favourites` | Bills |
|---|---|---|---|
| 2021 | +0.03% | +0.03% | +0.03% |
| 2022 | +3.28% | +0.81% | +2.03% |
| 2023 to 2026 | +24.47% | +25.80% | +19.72% |
| 2021 to 2026 | +28.58% | +26.85% | +22.18% |

**The thesis didn't hold.** The veto did what it was fitted to do in 2022: it turned the long-dated rule's 1.2% shortfall against bills into a 1.3% excess, by skipping the no favourites that bet against hikes while bill yields rose. But that year is the one whose losses suggested the veto, so it is in sample by construction. From 2023 to 2026, where the veto was not fitted, it earned 4.75% over bills against the long-dated rule's 6.08%: it skipped favourites that would have won. So the gain over the long-dated unit comes from 2022 alone, which the thesis named as a refutation. All 1,994 periods are after the source's publication in 2013, and there the mean excess was +0.003% a period, above 0, which is the family's lock-up premium, not the veto.

## What the unit had to do without

- **A proxy for the rate path.** DTB3 prices the policy rate over three months, an average of the next one or two meetings, not the meeting of each market. 30-day fed funds futures would give the probability of each meeting's decision. `kalshi-fed-far-favourites` already lists them under `wanted`.
- **No order book.** As in the family, an order fills only at a later taker trade on its side, so 98% of orders found no fill.
- **One rate cycle.** The sample holds one hiking cycle, so the veto's test is mostly one year.

## The literature

Page and Clemen (2013) and Bürgi, Deng and Whelan (2025) are already reviewed in `docs/literature/`. No new source was read, so no literature issue was opened.
