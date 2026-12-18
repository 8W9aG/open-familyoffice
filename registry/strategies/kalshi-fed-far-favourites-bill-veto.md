# Buy the favourite side of Kalshi's Fed decision markets one to four months out, unless a month's bill move is against it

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
