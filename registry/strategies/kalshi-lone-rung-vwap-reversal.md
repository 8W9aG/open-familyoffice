# Fade a quiet day's large move in a Kalshi Fed, CPI or payrolls threshold when its neighbours on the ladder did not share it

Draw `draw-1224231155`: a revise draw for a daily strategy in the prediction markets market. It revises `kalshi-daily-reversal`, as the fourth trial in that family. This thesis was written before any test.

## What failed before

- `kalshi-daily-reversal` read a day's move from two single trades. The move was often one small print. It was rejected.
- `kalshi-daily-vwap-reversal` read the move from each day's volume-weighted price, on at least 100 contracts a day. The mean position still lost 3.4%, and it was rejected.
- `kalshi-quiet-day-vwap-reversal` also left out the days with a CPI, payrolls or FOMC release. It did best, but it was rejected. Its CPI positions lost 16.9% on average and its Fed positions lost 23.8%. Its write-up gives the reason that is left: news that no calendar gives, such as a Fed speech or a producer-price release, still passes as a quiet day.

This revision keeps every part of the third trial and adds one test of news. The test reads the ladder's own prices, so it needs no calendar and no news feed. It does not drop the CPI or Fed series, because that choice would be fitted to the earlier results.

## The claim

A quiet day's 10c move in the volume-weighted price of one Kalshi threshold goes too far when the thresholds next to it did not share most of it. So the side that the move went against is too cheap. The return on the bankroll, after Kalshi's taker fee, is above the bill rate.

## The mechanism

Each event of these series is a ladder of markets, such as "above 0.2%" and "above 0.3%". One number settles them all. News about that number moves the whole distribution, so it moves thresholds that are next to each other together. One trader's order in one threshold moves only that threshold. Such a move carries little news, and it leaves the ladder out of line. Other traders then have a reason to push the price back. Those who lose to the rule are the traders who pressed one threshold and those who chased them.

There is evidence against the claim in this repo. `kalshi-ladder-vwap-momentum` tested the sign of the rest of the ladder over a week. It found that almost every 15c weekly move was shared in sign. So the sign separates little. This rule uses the size of the neighbours' move in place of its sign, and the span is a day, in which one order weighs more. If lone moves are also rare within a day, the rule trades little and can't pass.

## The sources

- Sung, M.-C., McDonald, D. C. J., Johnson, J. E. V., Tai, C.-C. and Cheah, E.-T. (2019), "Improving prediction market forecasts by detecting and correcting possible over-reaction to price movements", *European Journal of Operational Research* 272(1), 389–405. It is the source of the family's idea. It was published in 2019. The page that the first trial could read states no sample end, so none is given. Issue #1743 asks for its review.
- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: takers lose on Kalshi on average, so the edge must pay a taker's fee.
- Bixhili (2026), `docs/literature/kalshi-contract-efficiency.md`: simple contrarian rules lost on 244 other Kalshi contracts. This is evidence against the claim. Those rules did not compare the thresholds of one ladder.

## What the dependency graph says

`docs/tickers/KALSHI-FED.md` says that the graph has no edge to or from `KALSHI-FED`, because the series has no price. No report exists for `KALSHI-CPI` or `KALSHI-PAYROLLS`. The thesis uses no graph edge.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS`, with their earlier series, as their tickers name them.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Quiet: no decision is made when a CPI release, an Employment Situation release or an FOMC statement fell in the two days before it.
- Move: p is the volume-weighted mean yes price of the last `lookback` = 1 day, and p0 is that price for the day before it. A market is skipped when either day traded fewer than `min_contracts` = 100 contracts.
- Side: only when p is from 1 − `cap` = 0.15 to `cap` = 0.85. If p − p0 ≥ `move` = 0.10, the side is no. If p0 − p ≥ `move`, the side is yes.
- Ladder: the markets whose ids are the same once the threshold at the end is taken off. The neighbours are the nearest lower and the nearest higher threshold of the ladder that also have both p and p0. One neighbour is enough. A market with no neighbour is not bought, because the rule can't tell whether its move was news.
- Lone move: the mean of the neighbours' p − p0, divided by the market's own p − p0, must be under `shared` = 0.5. So the neighbours shared less than half of the move, or moved the other way.
- Stake: `stake` = 5% of the bankroll per market, as in the third trial.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

`shared` = 0.5 is fixed by reasoning: at that value, most of the move belongs to the one threshold. No other value is tried.

## The result expected, and what refutes it

Expected: fewer orders than the third trial's 134, a mean return of a position above 0 after fees, and smaller losses on CPI and Fed positions than in that trial.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects the unit over the family's 4 trials. The revision is also refuted if its mean return of a position is not above the third trial's: then the ladder did not separate order pressure from news.
