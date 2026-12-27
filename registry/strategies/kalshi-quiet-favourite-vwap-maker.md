# Bid as a maker for a favourite Kalshi Fed, CPI or payrolls side after a quiet day's 10c fall

Draw `draw-1227202630`: a revise draw for a daily strategy in the prediction markets market. It revises `kalshi-lone-rung-vwap-reversal` as the fifth trial in the `kalshi-daily-reversal` family. I wrote this thesis before any test.

## What failed before

- `kalshi-daily-reversal` read a day's move from two single trades, so one small print could trigger an order. The harness rejected it.
- `kalshi-daily-vwap-reversal` read the move from each day's volume-weighted price on at least 100 contracts a day. Its mean position still lost 3.4%, and the harness rejected it.
- `kalshi-quiet-day-vwap-reversal` skipped decisions when a CPI, payrolls or FOMC release fell in the two-day window. It earned +8.3% a year against bills' +3.7% a year (Sharpe +0.68, DSR 0.77 over 4 trials), yet the harness rejected it. Fees took 3.86% of starting capital, and 51 of 134 orders did not fill.
- `kalshi-lone-rung-vwap-reversal` kept `kalshi-quiet-day-vwap-reversal` and added a ladder-neighbour filter to drop shared moves. The harness rejected it (Sharpe +0.77, DSR 0.82 over 4 trials). Its own test refuted the ladder filter: shared moves reversed more strongly (+20.5% mean position return) than lone moves (−3.1%).

This revision drops the refuted ladder filter and starts from `kalshi-quiet-day-vwap-reversal`. It keeps the quiet two-day calendar window, the 100-contract daily volume-weighted price, the 10c move threshold and the 30-day close window. It also keeps the 5% stake and the hold to settlement. It does not drop CPI or Fed markets, because that choice would fit earlier results. Instead, it addresses two structural drags that remained in both the third and fourth trials:

1. **Taker execution.** Both trials crossed as takers, paying Kalshi's full taker fee (`0.07 × C × P × (1 − P)`, rounded up to the cent). Those fees took 3.86% of starting capital in the third trial and 2.26% in the fourth. Taker orders also missed 38% of entries because they required a later taker to buy the same side.
2. **Buying longshots (15c to 49c).** Both trials bought either side from 15c to 85c. On Kalshi, fitted profit crosses zero at 51c, and cheap contracts lose steeply. Makers earn positive post-fee returns (+1.9%) only at 50c and over (Bürgi, Deng and Whelan, 2025). Kalshi's fee as a share of the stake scales with `1 − P`, so longshots pay far higher percentage fees than favourites.

## The claim

Consider a Kalshi Fed, CPI or payrolls side that falls 10c in volume-weighted price on a quiet day. Suppose it still trades as a favourite (50c to 85c). Resting a maker bid at that side's last traded price for 24 hours earns more than bills after Kalshi's maker fee when held to settlement.

## The mechanism

On a quiet day between major macro releases, a 10c drop in a liquid threshold often reflects impatient order flow rather than permanent news. Two documented forces reinforce the fade when the rule trades only favourites as a maker:

- **Liquidity provision at one-quarter the fee.** Resting a maker bid for the fallen favourite offers to sell the surging longshot side to chasing takers. Kalshi's maker fee (`0.0175 × C × P × (1 − P)`) is one-quarter of the taker fee. At 50c to 85c, the maker fee is 0.26% to 0.88% of the stake, against 1.05% to 5.95% for a taker across 15c to 85c.
- **Favourite–longshot calibration away from expiry.** Present-biased traders avoid locking up 50c to 85c for one to four weeks. Retail takers overpay for cheap longshots (Page and Clemen, 2013, and Bürgi, Deng and Whelan, 2025). Buying only the favourite side aligns the reversal trade with that calibration bias instead of fighting it.

The losers are the impatient sellers who push a favourite down on a quiet day. The losers also include takers who chase the longshot side into the resting bid.

The main risk is adverse selection. In the contract replay, a maker bid fills only when a later taker trades strictly below the bid limit. That rule selects for moves that continue rather than reverse at once. Both `kalshi-jump-fade-maker` and `kalshi-taker-flow-fade-maker` lost ground to adverse selection on 15c to 85c bids. By contrast, `kalshi-quiet-dip-maker` improved on its taker parent when it limited maker bids to 50c to 85c favourites. This test checks whether quiet-day 100-contract VWAP signals with favourite-only maker bids overcome adverse selection over five trials.

## The sources

- Sung, M.-C., McDonald, D. C. J., Johnson, J. E. V., Tai, C.-C. and Cheah, E.-T. (2019), "Improving prediction market forecasts by detecting and correcting possible over-reaction to price movements", *European Journal of Operational Research* 272(1), 389–405. This is the source of the family's reversal idea. The journal published it in 2019. The page that the first trial could read states no sample end, so the spec gives none. Issue #1743 asks for its review.
- Bürgi, C., Deng, W. and Whelan, K. (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. Fitted Kalshi profit crosses zero at 51c, takers lose far more than makers, and makers earn +1.9% after fees on contracts priced 50c and over.
- Page, L. and Clemen, R. T. (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", *The Economic Journal* 123(568), 491–513, reviewed in `docs/literature/prediction-market-calibration.md`. Away from expiry, markets underprice favourites and overprice longshots.
- Bixhili, C. (2026), "Contract-Level Informational Efficiency in Prediction Markets: Measurable Ex Post, Not Predictable Ex Ante", SSRN 7673098, reviewed in `docs/literature/kalshi-contract-efficiency.md`. Simple contrarian rules lost on 244 other Kalshi contracts before and after costs. This is evidence against the claim.

## What the dependency graph says

`docs/tickers/KALSHI-FED.md` states that `registry/graphs/all.json` has no edge to or from `KALSHI-FED`, because the series has no price. No report exists for `KALSHI-CPI` or `KALSHI-PAYROLLS`. The thesis uses no graph edge.

## The exact rule

- Series: Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS`, with their earlier series, as their tickers name them.
- Decision: once a day at 00:00 UTC, for each open market that closes within `days_to_close` = 30 days. The replay buys each market at most once.
- Quiet: the rule skips the day when a CPI release, an Employment Situation release or an FOMC statement fell in the two days before it (`macro-calendar`).
- Move: `p` is the volume-weighted mean yes price of the last `lookback` = 1 day, and `p0` is that price for the day before it. The rule skips a market when either day traded fewer than `min_contracts` = 100 contracts.
- Side: only when `p` is from `1 − cap` = 0.15 to `cap` = 0.85. If `p − p0 ≥ move` = 0.10, the side is `no`. If `p0 − p ≥ move`, the side is `yes`.
- Favourite filter: read the chosen side's price `s` at the market's last trade up to the decision, rounded to the cent. Keep the order only when `low` = 0.50 ≤ `s` ≤ `cap` = 0.85.
- Entry: a resting maker bid for that side at limit `s`, for `stake` = 5% of the bankroll. The bid stays on the book for `rest` = 24 hours, or until the market closes when that is sooner. It fills only at later trades in which a taker sold that side strictly below `s`, up to each trade's size, paying Kalshi's maker fee.
- Exit: none. The replay holds each filled contract to its settlement.
- Idle cash earns the bill rate. The replay marks positions at their last traded price each day.
- Benchmark: cash.

I set every parameter before the test from the third trial (`days_to_close` = 30, `lookback` = 1, `min_contracts` = 100, `move` = 0.10, `cap` = 0.85, `stake` = 0.05) and from `kalshi-quiet-dip-maker` (`low` = 0.50, `rest` = 24). I try no other value.

## The result expected, and what refutes it

Expected: lower fee drag than `kalshi-quiet-day-vwap-reversal`'s 3.86% of starting capital and a mean return per position above 0 after maker fees. I also expect a higher Sharpe ratio and deflated Sharpe ratio than `kalshi-quiet-day-vwap-reversal` over the family's five trials.

A mean excess return over bills at or below 0 refutes the claim. A harness rejection over the family's 5 trials also refutes the claim. A Sharpe ratio at or below `kalshi-quiet-day-vwap-reversal`'s on the same five-trial run refutes the revision: then favourite-only maker bids did not overcome adverse selection.
