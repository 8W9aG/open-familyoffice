# Platinum futures while platinum is cheap against gold and in an uptrend, monthly

Draw `draw-1214211247`: a revise draw for `platinum-cheap-against-gold` (`horizon: monthly`, `market: futures`). This is trial 2 of family `platinum-cheap-against-gold`. This thesis was written before any test.

## The claim

Requiring platinum futures (`PL`) to be in a twelve-month uptrend (`return(price, 252) > 0`), in addition to `platinum-cheap-against-gold`'s gate that the gold-to-platinum ratio (`GC / PL`) is above its three-year mean, avoids holding platinum through secular bear markets where the ratio drifts higher as platinum falls. That single addition should cut the parent strategy's −62.9% maximum drawdown sharply and raise its net Sharpe ratio above `platinum-cheap-against-gold`'s +0.43 and `PL` buy-and-hold's +0.20.

## The mechanism

`platinum-cheap-against-gold` (trial 1) passed into `paper trade` with a net Sharpe ratio of +0.43 against `PL`'s +0.20, but its own write-up diagnosed two structural weaknesses:

1. **Secular value traps and a −62.9% drawdown.** When platinum falls for years while gold holds up (as after 2011, when European diesel market share shrank and autocatalyst demand weakened), the gold-to-platinum ratio trends steadily upward. Its three-year rolling mean lags the trend, so `zscore(GC/PL, 756) > 0` stays true almost continuously. The parent rule therefore held `PL` 74.4% of the time (mean gross exposure 72.6%), sat through the multi-year bear market, suffered a −62.9% maximum drawdown, and showed a heavy left tail (lower tail exponent 2.70 ± 0.17).
2. **Timing came from exits, not steady in-market alpha.** In trial 1's backtest record (`backtests/platinum-cheap-against-gold.json`), the strategy's in-market excess over `PL` was near zero (+0.0008% a period); its lead came almost entirely from stepping into bills when platinum was dear against gold before sharp drops (2008 and 2026).

Adding Moskowitz, Ooi, and Pedersen's (2012) twelve-month time-series momentum filter (`return(price, 252) > 0`) combines the parent's relative-value / crash-risk gate with trend confirmation, following Asness, Moskowitz, and Pedersen (2013):

- **Value plus momentum complement each other.** Across asset classes, including commodities, value and momentum correlate negatively (about −0.60 in Asness, Moskowitz, and Pedersen 2013, Table I), and funding-liquidity shocks load negatively on value (`t = −4.74`) and positively on momentum (`t = +3.58`). Value-only rules buy falling knives during sustained demand shifts or deleveraging episodes; a twelve-month trend filter keeps the book in three-month Treasury bills until the downtrend ends and prices begin recovering.
- **Who is on the other side.** Industrial hedgers and passive or value-only holders who stay long through multi-year structural declines bear the bear-market drawdowns that the trend gate skips, while late momentum buyers who chase platinum after it has become expensive relative to gold bear the blow-off reversals that the gold-to-platinum gate skips.

**Counter-arguments.** A twelve-month trend filter enters late after a sharp trough, missing the first months of a V-shaped recovery when platinum is cheapest against gold. In choppy, range-bound markets (such as 2016–2019), crossing the twelve-month return line can generate whipsaw trades and drag returns below bills. Cutting time in market roughly in half also leaves fewer in-market periods to establish statistical significance, especially once the family's deflated Sharpe ratio adjusts for two trials instead of one.

## The sources

- Huang, D. and Kilic, M. (2019). Gold, platinum, and expected stock returns. *Journal of Financial Economics* 132(3), 50–75, doi:10.1016/j.jfineco.2018.11.004. Published 2019; no sample end is stated in the abstract read by `es-gold-platinum`. Covered by open issue #2216. This is the main source of the family's core signal and sets `source.published: 2019` in the spec, so the harness splits the backtest at `2019-12-31`.
- Moskowitz, T. J., Ooi, Y. H., and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. Sample end: 2009; published: 2012. Provides the canonical 12-month (`252` daily bars) positive-return trend gate without tuning.
- Asness, C. S., Moskowitz, T. J., and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. Sample end: July 2011; published: June 2013. Provides the mechanism for pairing value with momentum to avoid value traps and funding-liquidity drawdowns.
- `platinum-cheap-against-gold` (registry), trial 1 of this family, whose backtest record (`verdict: paper trade`, net Sharpe +0.43, max drawdown −62.9%, time in market 74.4%) motivates this revision.

Because `2019-12-31` post-dates all three papers (2009/2012, 2011/2013, and 2019), the harness's `after the source` window is strictly out of sample for every cited source.

## What the dependency graph says

The latest build of the dependency graph (`registry/graphs/all.json`, built 2026-12-08) has no usable edge into `PL=F` (as checked by `scripts/ticker_profile.py PL` on 2026-12-13 for trial 1). No `docs/tickers/PL.md` research report exists yet. This thesis uses no dependency-graph edge.

## The exact rule

- **Ticker:** `PL` (traded). `GC` is read only (`reads`). Both are Yahoo Finance continuous front-month futures series, ratio-back-adjusted by the harness on the first bar after the last business day of the month before each contract month (#464, #2836).
- **Horizon:** monthly. The rule decides at the start of each month.
- **Signals and parameters (none tuned):**
  - `window: 756` — three-year rolling z-score window for `ratio(ticker(GC), ticker(PL))`, unchanged from `platinum-cheap-against-gold` and `es-gold-platinum`.
  - `trend: 252` — twelve-month return window (`return(price, trend)`), from Moskowitz, Ooi, and Pedersen (2012).
  - `zero: 0` — threshold for both conditions.
- **Gate (`when`):** `zscore(ratio(ticker(GC), ticker(PL)), window) > $zero and return(price, trend) > $zero`. Hold `PL` when both conditions hold; otherwise hold three-month US Treasury bills (`DTB3`).
- **Sizing:** `weights: equal`, `side: long` — 100% in `PL` when the gate is open, with no leverage.
- **Benchmark:** `PL` bought and held.
- **Family:** `platinum-cheap-against-gold` (trial 2 of 2).

## The result expected, and what refutes it

**Expected:**

- Time in market drops from trial 1's 74.4% to roughly 30%–45%.
- Maximum drawdown falls substantially from trial 1's −62.9% to below −45% (expected around −25% to −45%), with annualised volatility falling below 20% (against trial 1's 22.1% and `PL`'s 28.1%).
- Net Sharpe ratio rises above trial 1's +0.43 (or at minimum stays well above `PL` buy-and-hold's +0.20 while halving drawdown risk), and excess return over `PL` remains positive after `2019-12-31`.
- Turnover increases modestly compared to trial 1 because the 12-month return crosses zero more often than the 3-year ratio z-score, though monthly rebalancing should keep costs well within Carver's one-third trading-speed limit.

**Refuted if:**

- Maximum drawdown is not meaningfully reduced below trial 1's −62.9% (specifically, if it remains worse than −50%), or
- Net Sharpe ratio fails to beat `PL` buy-and-hold (or drops below trial 1's +0.43 without an offsetting risk reduction), or
- Mean excess return over `PL` after `2019-12-31` is not above zero, or
- The harness's deflated Sharpe ratio (adjusted for 2 trials in the family) does not pass.
