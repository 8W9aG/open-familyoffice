# Buy the favourite side of Kalshi's Fed decision markets one to four months out, unless a month's bill move is against it and the Fed can reach its threshold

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
