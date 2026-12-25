# Platinum futures while platinum is cheap against gold and in an uptrend, monthly

Draw `draw-1214211247`: a revise draw for `platinum-cheap-against-gold` (`horizon: monthly`, `market: futures`). This is trial 2 of family `platinum-cheap-against-gold`. This thesis was written before any test.

## In brief

- **Claim:** adding a twelve-month uptrend filter to `platinum-cheap-against-gold` avoids secular bear markets and cuts its maximum drawdown.
- **Rule:** Each month, hold `PL` when `GC / PL` is above its 756-bar mean and `PL` has a positive 252-bar return, else bills.
- **Result:** Sharpe +0.39 against `PL`'s +0.17 from 2004 to 2026, with a drawdown of 44% against 74%, and a DSR of 0.967 with price impact and the sales on bars of volume 0 (#4191); candidate.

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

## The result

The test ran `scripts/backtest.py platinum-cheap-against-gold-uptrend` on Yahoo's daily `PL=F` and `GC=F` bars from 2004-01-06 to 2026-12-14 (5,158 periods). Idle cash earned the three-month US Treasury bill rate (`DTB3`). The rule ran once as specified.

**Verdict label: paper trade.** The deflated Sharpe ratio is 0.971 against the 0.95 level over two trials. StepM rejects zero alpha at a 10% family-wise error rate. Its Sharpe ratio over bills beats `PL` buy-and-hold by 0.010381 a period after costs and UK tax. Against a random exposure of the same size, timing sits at the 94.6th percentile (`p = 0.055`), so it does not qualify for the shared pool.

| Metric | Strategy, net | PL bought and held |
| --- | --- | --- |
| Total | +401.9% | +103.8% |
| A year | +7.3% | +3.2% |
| Volatility | 15.5% | 28.1% |
| Sharpe ratio | 0.40 | 0.19 |
| Max drawdown | −45.6% | −71.4% |

The rule held `PL` 36.3% of the time (mean gross exposure 34.1%), down from trial 1's 76.5%. Annualised volatility fell to 15.5% from 28.1%, and maximum drawdown fell to −45.6% from trial 1's −62.9%. Trading costs took 4% of the Sharpe ratio before costs, well within Carver's one-third limit. Flattening all 36 flagged suspect futures bars leaves the Sharpe ratio at 0.38, DSR at 0.963, and the verdict unchanged at `paper trade`.

**After the source.** The harness splits at 2019-12-31, the publication year of Huang and Kilic (2019). Before that date (3,407 periods), the strategy earned a Sharpe ratio of +0.67 against `PL`'s +0.20, with mean excess +0.019% a period. After 2019-12-31 (1,751 periods), the strategy earned +0.31 against `PL`'s +0.34, with mean excess −0.023% a period.

**Mixed outcome against the thesis.** The rule met its risk-reduction goal and passed the harness gates (`paper trade`, DSR 0.971). However, it did not raise the net Sharpe ratio above trial 1 (+0.40 vs +0.43/+0.45), and its mean excess over `PL` after 2019-12-31 was negative (−0.023% a period). The lower tail exponent also stayed heavy at 1.92 ± 0.12.

## What it did without

- **The full text of Huang and Kilic (2019).** Only the abstract was read by an earlier unit, and the paper studies equity returns rather than platinum futures.
- **A complete platinum series before 2010.** Yahoo's `PL=F` has missing daily bars from 2006 to 2009 (#2219) and 36 flagged suspect bars, though flattening them preserves the `paper trade` verdict.
- **Clean back-adjusted futures.** Yahoo's front-month series are ratio-adjusted by the harness on estimated roll dates rather than Norgate's stated roll schedule (`wanted`).
- **Enough post-source history.** Only 1,751 daily bars follow 2019-12-31, and the strategy is in the market only 36.3% of the time.

## Literature issues opened

None. Huang and Kilic (2019) is tracked by #2216; Moskowitz, Ooi, and Pedersen (2012) and Asness, Moskowitz, and Pedersen (2013) are already reviewed in `docs/literature/`.

**Note, 2026-12-23 (#3492): the verdict is now "rejected", not "candidate".** Protocol version 15 charges square-root price impact on each price fill, with `Y = 0.5`. The Sharpe ratio over the bills goes from +0.40 to +0.33, and the deflated Sharpe ratio goes from 0.971 to 0.936, under the level of 0.95. The text above gives the record before price impact.

**Note, 2026-12-25 (#4191): the verdict is now "candidate", not "rejected".** Yahoo gives `PL=F` a volume of 0 on about 1,800 days, although the price moved. The harness made no fill on such a day. So the rule still held platinum on days when its gate was shut, such as in the falls of March 2008 and March 2020. Now the harness reads that volume as unknown and makes the fill. On the same bars, the Sharpe ratio over the bills goes from +0.33 to +0.39, and the largest drawdown goes from 51.4% to 44.3%, under the cap of 50%. The deflated Sharpe ratio over two trials goes from 0.936 to 0.967. The monthly Sharpe ratio still doesn't beat platinum's by enough (one-sided p 0.17), so the label isn't paper trade. The warning "cut fills" stays: `PL` trades few contracts on some days, and the volume cap cut the rule's fills in 62 periods.
