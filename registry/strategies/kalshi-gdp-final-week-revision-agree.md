# Follow the last week's GDPNow revision in Kalshi's GDP markets only where the nowcast is past the threshold

Draw `draw-1214085602`: a revise draw for a weekly strategy in the prediction markets market. It names `kalshi-gdp-final-week-revision`. This unit is a new trial in that unit's family (`family: kalshi-gdp-final-week-revision`), not a replacement: the earlier unit's result stays published. This thesis is committed before any code is written and before any backtest is run.

## What failed in the earlier unit

`kalshi-gdp-final-week-revision` bought the side of each GDP market that the past week's GDPNow revision favoured, in the market's last 7 days. The harness rejected it, with Sharpe +0.36, a deflated Sharpe ratio of 0.863 and a mean gross exposure of 0.03%. Its write-up found two faults:

- **The largest losses were on the far side of the print.** A revision moves every threshold the same way, so the rule bought yes after a rise even where the nowcast was still below the threshold. In the second quarter of 2025 it bought yes at 3.0% at 28c and lost $6,476. In the fourth quarter of 2024 it bought no at 2.0% and lost $4,144 when the print was 2.3%. The eight quarters other than the first quarters of 2022 and 2025 lost $5,442 together.
- **Most orders did not fill.** 83 of its 113 orders found no later taker trade on their side within a day. An unfilled order was made again the next day only while the revision still held.

## The claim

In the last seven days before the BEA's advance estimate, a GDPNow revision of 0.3 points or more over the past seven days is not yet fully in the prices of Kalshi's GDP markets, at the thresholds that the nowcast has already passed. So after a rise, yes is underpriced on each market whose threshold is at least 0.5 points below the latest nowcast. After a fall, no is underpriced on each market whose threshold is at least 0.5 points above it. Buying that side at 15c to 85c as a taker, and holding it to the payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **The revision is news, and the level says where the news lands.** GDPNow's last revisions take in the data that the BEA itself uses, and its error is smallest just before the release (Higgins, 2014). A revision tells the direction of the news. The level tells which thresholds the news has carried the nowcast past. A market whose threshold is near the nowcast is close to a coin flip whatever the revision, so the rule doesn't trade it.
- **A thin market underreacts.** Ottaviani and Sørensen (2015) show that the price of a binary market underreacts to news when traders have different beliefs and each can stake only a bounded amount. Wolfers and Zitzewitz (2004) find that a prediction market follows news with a lag behind deeper markets (`docs/literature/prediction-markets-survey.md`).
- **Who loses:** the makers whose resting quotes are not updated after a revision, and the traders who hold on to the nowcast of a week earlier or to the last print.

What is new here, against the other Kalshi GDP units: `kalshi-gdp-nowcast` read only the level, with a margin of 1.0 point, over the last 90 days. It lost where the market disagreed with a nowcast that had not moved. `kalshi-gdp-final-week-revision` read only the revision. This unit needs both: a fresh revision, and a nowcast already past the threshold on the revision's side.

## The sources

- **Main source:** Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. It is a theoretical model with no data sample, so it states no sample end. **Published:** 2015. Kalshi's GDP markets start in 2021, so all of the backtest is after the source.
- Higgins, P. (2014), "GDPNow: A Model for GDP 'Nowcasting'", Federal Reserve Bank of Atlanta Working Paper 2014-7.
- Wolfers, J. and Zitzewitz, E. (2004), "Prediction Markets", *Journal of Economic Perspectives* 18(2), 107–126, reviewed in `docs/literature/prediction-markets-survey.md`.
- The write-ups of `kalshi-gdp-final-week-revision` and `kalshi-gdp-nowcast`.

**Hindsight:** the margin filter comes from the earlier unit's losses, which this unit's backtest spans again. So the span is not out of sample for the filter. The family counts this unit as its second trial, and the deflated Sharpe ratio counts both.

## What the dependency graph says

`registry/graphs/all.json` has `fred/GDPNOW` as a member, but `KALSHI-GDP` is not a member, so no edge goes into or out of it. There is no research report `docs/tickers/KALSHI-GDP.md`. So the thesis uses no edge of the graph, and none agrees or disagrees with it.

## The exact rule

- Series: Kalshi's GDP markets (`KXGDP`, with the earlier `GDP`). The market's id names its threshold T, such as `KXGDP-25JUL30-T3.5`. Yes pays when the advance estimate of the quarter before the market's close is above T. The threshold and the quarter are read as in `kalshi-gdp-nowcast`.
- Signal: FRED's `GDPNOW`, with each ALFRED vintage known from the day after its release, as the store gives it.
- Decision: once a day at 00:00 UTC, for each open market with a trade that closes within `days_to_close` = 7 days. Each market is bought at most once.
- Revision: n is the latest nowcast of the market's quarter known at the decision, and n0 is the latest one that the rule noted at or before `lookback` = 7 days earlier. A market with no n0 is skipped. If n − n0 ≥ `revision` = 0.3 points, the side is yes. If n0 − n ≥ 0.3, the side is no. Else buy nothing. This is the earlier unit's rule, unchanged.
- Agreement, new: buy yes only if n − T ≥ `margin` = 0.5 points. Buy no only if T − n ≥ 0.5 points.
- Band: buy the side when its last traded price is from `low` = 15c to `high` = 85c.
- Stake: `stake` = 5% of the bankroll per market, at the time of the decision.
- Fill, changed: as a taker, at the prices of later trades in which a taker bought the same side, up to each trade's size. The part of the order that is not filled stays on the book until the market closes or the advance estimate is released, whichever is first. Kalshi's taker fee is paid on each fill.
- Exit: none. Each contract is held to its payout.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

The margin of 0.5 points is half of `kalshi-gdp-nowcast`'s 1.0 point, because the nowcast's error is smaller in the last week. It and the other values are set here, before any test. No other value will be tried.

## The result expected, and what refutes it

Expected: fewer positions than the earlier unit's 30 fills, a larger share of them won, and a mean excess return over bills above 0 with a smaller drawdown than its 3.4%.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. The agreement filter is refuted if the sides bought win no more often than their mean price with the fee, or if it gains less on each dollar staked than the earlier unit's +17.6%.
