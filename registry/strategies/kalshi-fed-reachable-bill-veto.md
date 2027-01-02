# Buy the favourite side of Kalshi's Fed decision markets one to four months out, unless a month's bill move is against it and the Fed can reach its threshold

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

## In brief

- **Claim:** Kalshi's far Fed favourites beat bills once those that a month's bill move opposes are skipped, where the Fed can reach the threshold.
- **Rule:** From 120 to 30 days out, buy yes at 75c to 95c or no at 5c to 25c with 2%, unless DTB3 moved 0.15 against it and the threshold is within 0.25 a meeting.
- **Result:** Sharpe +0.36 and +4.4% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 2.0%; rejected.

## The claim

Far from expiry, Kalshi's Fed rate decision markets underprice the favourite side, because buyers won't lock up money for months (Page and Clemen 2013). `kalshi-fed-far-favourites-bill-veto` skipped each favourite that a month's move in the 3-month bill yield opposed. That veto removed the 2022 losers, but from 2023 to 2026 it also skipped favourites that won. A favourite can lose to a move in the rate path only when the Fed can move the rate past the market's threshold before the market's meeting. So apply the veto only to a market whose threshold is within 25 basis points a meeting of the federal funds rate, counted up to and including the market's own meeting. Keep every other favourite. The return on the bankroll, after Kalshi's fee and with the money tied up for one to four months, is above the bill rate, and above the parent's from 2023 to 2026.

## What this revision addresses

This is a new trial in the `kalshi-fed-far-favourites` family, its sixth. The family's five trials are all rejected:

- `kalshi-fed-far-favourites` (30 to 100 days, 80c to 95c): Sharpe +0.05 on the newer data. 10 of its 15 losses were in 2022, on the no side of a threshold that the Fed then passed.
- `kalshi-fed-long-dated-favourites` (30 to 120 days, 75c to 95c): Sharpe +0.37 and +4.5% a year. Positive in sign, too small for its noise.
- `kalshi-fed-favourites-maker` (as a maker): Sharpe −0.48.
- `kalshi-fed-resting-far-favourites` (resting taker orders): Sharpe −0.01.
- `kalshi-fed-far-favourites-bill-veto` (the long-dated rule, less the favourites that a 15-basis-point move of DTB3 over 28 days opposes): Sharpe +0.53 and +4.7% a year. Its write-up found that the whole gain over the long-dated rule was in 2022, the year that suggested the veto. From 2023 to 2026 it made 4.75% over bills against the long-dated rule's 6.08%, because it skipped favourites that would have won.

The parent's veto is one switch for all markets: when bill yields fell, it skipped every yes favourite, whatever its threshold. But a yes on "above 3.75%" when the funds rate is 4.83% and two meetings remain loses only if the Fed cuts by more than a point in two meetings. A falling bill yield says nothing about that, so the veto only removed a lock-up premium. This revision keeps the parent's window, band, stake, one-day taker orders, lookback and move. It adds one condition to the veto, which is fixed by the Fed's usual step of 25 basis points, not searched.

This revision is fitted to what the parent's write-up found about 2023 to 2026, so that span is not out of sample for it in the strict sense: the idea came from its losses. The deflated Sharpe ratio counts it as the family's sixth trial. The write-up reports 2022 and 2023 to 2026 apart.

## The mechanism

A Fed market's favourite far from the meeting earns a premium for the lock-up of money (Page and Clemen 2013; Bürgi, Deng and Whelan 2025 on Kalshi). One surprise in the rate path removes a year of it. The 3-month bill yield prices the expected policy rate over the next three months. When it moves 15 basis points in four weeks, the market expects a move in the rate. Such a move can flip only the markets whose threshold is near the rate: the Fed moves in steps of 25 basis points at a meeting, and a market's threshold that is more than one step a meeting away needs a larger move than the bill market prices. So the veto removes the near favourites, where the seller may be right, and keeps the far ones, where the lock-up premium is the only reason for the low price.

Who loses: the buyers of the longshot side of the kept markets, as in the family's thesis.

## The sources

- Page and Clemen (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", *The Economic Journal* 123(568), reviewed in `docs/literature/prediction-market-calibration.md`. Prices far from expiry are pulled toward 50c, so favourites are underpriced. The source states its issue as May 2013 and no last day of its data, so the spec gives `published: 2013` and no `sample_end`, as the family's other members do. All of Kalshi's data, from 2021, is after it.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: the favourite–longshot bias on Kalshi.
- `kalshi-fed-far-favourites-bill-veto`'s write-up: the 2023 to 2026 favourites that its veto skipped.
- `kalshi-fed-bill-lead`: the 28-day, 15-basis-point DTB3 move, used as is.
- `kalshi-fed-hike-follow`: the daily federal funds rate as FRED's DGS3MO less T3MFF, used as is.

## What the dependency graph says

The dependency graph has no edge to or from `KALSHI-FED`, because the series has no price (`docs/tickers/KALSHI-FED.md`, section 4). So the rule uses no edge.

## The exact rule

- Series: Kalshi's `KXFED` and its earlier `FED-` markets, each one threshold for one meeting.
- Decision: once a day at 00:00 UTC, for each market that is open, has a threshold in its id, and closes from `min_days_to_close` = 30 to `days_to_close` = 120 days later. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. From `low` = 0.75 to `high` = 0.95, the side is yes. From 0.05 to 0.25, the side is no. Else nothing.
- Move: FRED's DTB3 as known at the decision, and its change over `lookback` = 28 days. A rise of `move` = 0.15 points or more favours yes. A fall of 0.15 or more favours no.
- Reach: the funds rate is the last day's DGS3MO less T3MFF, as known at the decision. The market's meetings are the UTC close days of the open markets with a threshold that close after the decision, up to and including the market's own close day. The market is in reach when its threshold is within `reach` = 0.25 points times its meetings of the funds rate. When the funds rate is unknown, every market is in reach, so the rule is the parent's.
- Veto: skip a favourite in reach whose side is the opposite of the side that the move favours. Keep every favourite out of reach.
- Stake: `stake` = 2% of the bankroll per market.
- Fill: as a taker, at later trades in which a taker bought the same side, within one day, with Kalshi's taker fee.
- Exit: none. Each contract is held to its settlement. Idle cash earns the bill rate.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: more positions than the parent and fewer than `kalshi-fed-long-dated-favourites`. From 2023 to 2026, an excess over bills above the parent's 4.75%, near the long-dated rule's 6.08%. In 2022, an excess near the parent's. A Sharpe ratio above the parent's +0.53.

Refuted if the mean excess return over bills is at or below 0, if the excess from 2023 to 2026 is not above the parent's, or if the Sharpe ratio is not above the parent's.

## The test

`scripts/backtest.py kalshi-fed-reachable-bill-veto --family` replayed the rule on every `KXFED` and `FED-` market from 4 July 2021 to 20 December 2026, 1,996 daily periods, with `open_familyoffice/betting/event_replay.py`. The step is `open_familyoffice/strategies/kalshi/fed/kalshi_fed_reachable_bill_veto.py`. It takes the family's `step` with this spec's parameters, reads the parent's veto, and applies it only to a market in reach. `lookback` and `move` are `kalshi-fed-bill-lead`'s, and `reach` is the Fed's usual step, not tuned. It ran once.

The family now has six trials, and the run refreshed each member's record to count them. No member's verdict changed: all six are rejected.

## The result

**Rejected.** The rule made +4.4% a year against bills' +3.7% a year, with a Sharpe ratio of +0.36, a volatility of 2.2% a year and a largest drawdown of 2.0%. The mean excess over bills was +0.002% a day, so the excess check passed. But the deflated Sharpe ratio was 0.372 over the family's 6 trials, under the level of 0.95, and StepM did not reject a zero alpha at a family-wise error of 10%.

Of 11,624 daily orders, 262 filled at a later taker trade on the same side within a day. `kalshi-fed-long-dated-favourites` placed 11,796 orders and filled the same number, 262, and the parent placed 10,219 and filled 243. Kalshi's fees came to 1.10% of the starting capital. The mean gross exposure was 5.3%.

Compounded from the records' daily returns:

| Span | This rule | `kalshi-fed-far-favourites-bill-veto` | `kalshi-fed-long-dated-favourites` | Bills |
|---|---|---|---|---|
| 2021 | +0.03% | +0.03% | +0.03% | +0.03% |
| 2022 | +0.81% | +3.28% | +0.81% | +2.03% |
| 2023 to 2026 | +25.76% | +24.50% | +25.83% | +19.75% |
| 2021 to 2026 | +26.81% | +28.61% | +26.88% | +22.21% |

**The thesis didn't hold.** Of its three tests, one passed and two failed:

- The mean excess over bills was above 0. That is the family's lock-up premium, which the long-dated rule earns too.
- From 2023 to 2026, the rule earned 6.01 points over bills, above the parent's 4.75 and near the long-dated rule's 6.08, as expected.
- But its Sharpe ratio, +0.36, is under the parent's +0.53, and in 2022 it lost 1.2 points to bills, as the long-dated rule did, where the parent gained 1.3.

The reach removed almost all of the veto. The rule's orders filled exactly where the long-dated rule's did, and its returns are that rule's within 0.1 points. So the favourites that the parent's veto skipped with profit in 2022 were out of reach: bets against hikes at thresholds more than 25 basis points a meeting above the funds rate. In 2022 the Fed raised the rate by 75 basis points at four meetings, so a step of 25 basis points a meeting understated how far the rate could go. The mechanism's premise, that a far threshold can't be crossed, was wrong in the one year in which the veto mattered. All 1,996 periods are after the source's publication in 2013 (the `after the source` check), and there the mean excess was +0.002% a period, above 0.

## What the unit had to do without

- **The size of the next move.** The reach treats every meeting as a move of at most 25 basis points. 30-day fed funds futures would price each meeting's move, and so each market's chance to be crossed. They are under `wanted`.
- **A proxy for the rate path.** As in the parent, DTB3 prices the policy rate over three months, not each meeting.
- **No order book.** As in the family, an order fills only at a later taker trade on its side, so 98% of orders found no fill.
- **One rate cycle.** The sample holds one hiking cycle, so a veto's test is mostly one year.

## The literature

Page and Clemen (2013) and Bürgi, Deng and Whelan (2025) are already reviewed in `docs/literature/`. No new source was read, so no literature issue was opened.
