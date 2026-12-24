# Buy the favourite side of Kalshi's Fed decision markets in the blackout, only where one-month bills agree

Draw `draw-1224003753`: a revise draw for a weekly strategy in the prediction markets market, of `kalshi-fed-blackout-favourites`. This thesis was written before any code or test. This unit is the sixth trial of the family `kalshi-fed-final-week-favourites`, after the parent `kalshi-fed-final-week-favourites`, `kalshi-fed-final-week-maker`, `kalshi-fed-blackout-favourites`, `kalshi-fed-blackout-deep-favourites` and `kalshi-fed-blackout-resting-favourites`.

## The claim

In the FOMC blackout, a favourite of Kalshi's Fed markets fails less often when the policy rate that one-month Treasury bills imply falls on the same side of its threshold. A taker who buys only those favourites, and who keeps each order on the book until the close, earns more than bills after Kalshi's taker fee, and more for its risk than one who buys every favourite.

## What failed in the family

- **`kalshi-fed-blackout-favourites`**, the unit that this draw revises, bought 48 favourites, and 44 of the 46 that settled won. It still earned less than bills. Its winners were partial fills, and its two losses were whole stakes.
- **`kalshi-fed-blackout-resting-favourites`** fixed the partial fills. Each order stayed on the book until the close, so the winners grew to the stake. The mean exposure passed the harness's least of 1%, and the excess over bills turned positive, at about +1.3% a year. But the same two losses still took a whole stake each, and the deflated Sharpe ratio was 0.45 against the level of 0.95.

So the size is fixed, and the losses are not. Each write-up in the family names the same gap: "No independent view of the decision. The rule reads the favourite from Kalshi's own price."

This revision keeps the resting order, and changes one thing from `kalshi-fed-blackout-resting-favourites`. **It buys a favourite only when the rate that one-month bills imply after the meeting falls on the favourite's side.** The band, the window, the stake, the fill and the exit stay. So the comparison with that unit measures only the filter.

## The mechanism

- **Why favourites pay.** The FOMC leads traders to its decision before the blackout, and says nothing in public during it. Bürgi, Deng and Whelan find that cheap contracts on Kalshi win much less often than their price says. The rule sells to the buyers of the long shot.
- **Why the filter should help.** A favourite at 80c to 97c can be dear for two reasons. The committee has signalled the outcome, or Kalshi's few traders are too sure. The bill market is much deeper, and other people trade it. When it prices the other outcome, the second reason is more likely.
- **Why it may fail.** Diercks, Katz and Wright (2026) find Kalshi's Fed prices at least as good as fed funds futures, which price a meeting better than bills do. One-month bills also move with their supply, the debt ceiling and month ends. So the filter may drop good favourites and keep the bad ones. And with two losses in the family, a filter has little to remove.

## What I knew before the test

This is not a clean test, and the result must be read so:

- I had read the write-ups of the whole family, and so the count of its losses. I did not look up which meetings the two losses were, or what bills implied then.
- I had read `kalshi-fed-doubt-bill-path`, which uses the same implied rate to choose a side near 50c. It was rejected with 15 positions, and it was wrong in September 2024 and September 2026. That is evidence against the signal where the decision is in doubt. This unit asks another question: whether the signal helps where Kalshi is already at 80c or more.
- I had read the report on `KALSHI-FED` (`docs/tickers/KALSHI-FED.md`, `data_through: 2026-12-14`), which covers the whole sample.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19 (`docs/literature/kalshi-makers-takers.md`). The source gives its sample end as April 2025 and its text as September 2025, with no day for either. So the spec gives no `source` dates, as in the family's other trials, and the write-up reports the span after April 2025 by hand.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`.
- Diercks, Katz and Wright (2026), FEDS 2026-010 (#1321), which argues against the filter.

The conversion from the bill yield to an implied rate is arithmetic, from `kalshi-fed-doubt-bill-path`, not a result from a source.

## What the dependency graph says

The graph has no edge to or from `KALSHI-FED`, because the series has no price (`docs/tickers/KALSHI-FED.md`, section 4). The rule uses no edge, so it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day, with each FRED series as known then:

- **Series:** Kalshi's `KXFED` and its earlier `FED-` markets (`KALSHI-FED`), with a threshold in their id.
- **The favourite:** for each open market that closes within `days_to_close: 11` days, the last traded yes price. From `low: 0.80` to `high: 0.97`, the side is yes. From 0.03 to 0.20, it is no. Else there is none.
- **The implied rate:** as in `kalshi-fed-doubt-bill-path`. The effective funds rate is `DGS3MO` less `T3MFF`, and the target's upper bound is that rate rounded up to a multiple of 0.25. The priced change is the last `DGS1MO` less its value on the first day after the last FOMC statement's UTC day, divided by the share of the month after the meeting, (`month: 30` − days to the close) / 30. The implied rate is the upper bound plus the priced change.
- **Agreement:** bills favour yes when the implied rate is 0.125 points or more above the threshold, and else no. Buy the favourite only when bills favour the same side. When the implied rate isn't known, buy nothing. A market that is skipped on one day can be bought on a later day.
- **Stake:** `stake: 0.10` of the bankroll per market, and never more than the cash.
- **Fill:** as a taker, only at the prices of later trades in which a taker bought the same side, up to each trade's size, with Kalshi's taker fee. The part that is not filled stays on the book until the market closes.
- **Exit:** none. Each contract is held to its settlement.
- **Benchmark:** cash, as three-month Treasury bills.

No parameter is searched. Each comes from `kalshi-fed-blackout-resting-favourites` or `kalshi-fed-doubt-bill-path`.

## The result expected, and what refutes it

Expected: fewer positions than `kalshi-fed-blackout-resting-favourites`, a higher share of winners, a Sharpe ratio above its +0.22, and a mean excess over bills above 0. I don't expect the deflated Sharpe ratio to reach 0.95, because the sample has about 45 meetings and the family now has 6 trials.

The claim is refuted if the mean excess over bills is at or below 0, if the Sharpe ratio is at or below that of `kalshi-fed-blackout-resting-favourites` in the same run, or if the harness rejects the unit. If the filter drops winners and keeps both losses, one-month bills carry no news about Kalshi's favourites.
