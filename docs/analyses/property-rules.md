# Rules that a buyer of UK homes could follow (#4572)

This study tests three rules that choose when and where to buy a home in England and Wales. It follows [property.md](property.md) (#1714), which bought the typical home in every month since January 1995. Each rule uses only data that was public at the purchase date. Each rule counts as one trial in the study (three trials in total).

## Decisions

**Only the yield-spread rule improved on buying at every date, and mainly on 5-year leveraged holds.** The table shows mean yearly returns in pounds, after every cost and tax, over each rule's eligible months. **Blended** puts skipped months into after-tax Treasury bills. **Selected** averages only the months when the rule bought.

| Trial | Rule | Hold | Owner | Eligible | Active | Buy every date | Blended | Selected |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Yield spread >= 2% | 5y | Cash | 314 | 84% | 5.75% | 6.26% | 7.18% |
| 1 | Yield spread >= 2% | 5y | Mortgage | 314 | 84% | 9.16% | 12.91% | 15.06% |
| 1 | Yield spread >= 2% | 10y | Cash | 254 | 81% | 5.91% | 5.72% | 6.90% |
| 1 | Yield spread >= 2% | 10y | Mortgage | 254 | 81% | 10.62% | 10.84% | 13.24% |
| 2 | Regional index fell | 5y | Cash | 302 | 26% | 5.55% | 2.12% | 2.93% |
| 2 | Regional index fell | 5y | Mortgage | 302 | 26% | 8.65% | 2.35% | 3.78% |
| 2 | Regional index fell | 10y | Cash | 242 | 22% | 5.60% | 2.24% | 4.21% |
| 2 | Regional index fell | 10y | Mortgage | 242 | 22% | 10.03% | 3.25% | 8.71% |
| 3 | UK REITs rose (IUKP.L) | 5y | Cash | 137 | 61% | 3.79% | 2.69% | 3.90% |
| 3 | UK REITs rose (IUKP.L) | 5y | Mortgage | 137 | 61% | 7.25% | 5.16% | 7.93% |
| 3 | UK REITs rose (IUKP.L) | 10y | Cash | 77 | 78% | 4.34% | 3.50% | 4.34% |
| 3 | UK REITs rose (IUKP.L) | 10y | Mortgage | 77 | 78% | 8.87% | 7.05% | 8.90% |

- **Yield spread helped most by sitting out 2005 to 2008.** When mortgage rates rose close to gross yields, the rule stopped buying. That avoided the worst leveraged 5-year losses and lifted the 5-year mortgage blended return by 3.75 points a year.
- **Buying after a regional fall failed.** Waiting for a fall missed the whole 1996 to 2004 boom. Even inside active months since 2005, falling regions trailed the rest of the market.
- **Waiting for UK REITs to rise lost to cash drag.** Over 10-year holds from 2010 to 2016, `IUKP.L` gave almost zero timing edge. Sitting in bills during the 22% of months when REITs were down cut returns by 0.84 points (cash) and 1.82 points (mortgage).
- **No rule changed the post-2005 verdict against shares.** Since 2005, the best 10-year cash rule returned 3.13% blended (4.35% selected), well below the 9.1% that developed-world shares earned in [property.md](property.md).

## The point-in-time index

The repeat-sales index in [property.md](property.md) fits all sales through June 2026 at once. A rule at an earlier date cannot see later sales. `open_familyoffice/property/repeat_sales.py` now provides `vintages`, which fits the Case-Shiller index at each cutoff month `k` using only pairs with `sold <= k`.

- **Registration lag.** Following `scripts/property_pull.py`, a sale in month `m` counts as known at purchase month `m + 4`.
- **Revisions are real.** Across 10 regions (3,660 region-months), the point-in-time 12-month index change revised by 1.75 points on average against the full-sample index (95th percentile 6.04 points). The sign of the 12-month change flipped in 129 region-months (3.5%). Across 40 region-type cells, the mean absolute revision was 2.10 points, with sign flips in 5.0% of cell-months.
- **Look-ahead bias would have flattered Rule 2.** Running `regional-fall` on the full-sample index instead of the point-in-time index would have added 14 false active months before 2005. On 10-year holds, that look-ahead version reported 5.72% selected (cash) and 11.37% (mortgage), compared with 4.21% and 8.71% point in time.

## The three trials

We fixed all three rules and their lags before reading any forward returns (`open_familyoffice/property/rules.py`). `scripts/property_rules.py` replays each purchase with `open_familyoffice/property/replay.py` and puts skipped months into after-tax Treasury bills via `open_familyoffice/property/funds.py`.

### Trial 1: high gross yield against the mortgage rate (`yield-spread`)

At purchase month `t`, the rule computes each cell's known gross yield (`12 * rent[t - 2] / average[t - 4]`) minus the known landlord mortgage rate (`mortgage[t - 1] + 0.6%`). It buys every cell where that spread is at least 2 percentage points, weighted by pair counts.

| Hold | Era | Owner | Active | Buy every date | Blended | Selected | Where | When |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5y | before 2005 | Cash | 98% | 10.49% | 11.46% | 11.62% | +0.99% | +0.15% |
| 5y | since 2005 | Cash | 76% | 2.97% | 3.21% | 3.82% | +0.09% | +0.76% |
| 5y | since 2015 | Cash | 100% | 3.36% | 3.63% | 3.63% | +0.27% | +0.00% |
| 5y | since 2005 | Mortgage | 76% | 1.80% | 5.85% | 7.28% | +0.45% | +5.04% |
| 5y | since 2015 | Mortgage | 100% | 5.64% | 6.59% | 6.59% | +0.95% | +0.00% |
| 10y | before 2005 | Cash | 98% | 8.40% | 8.81% | 8.94% | +0.44% | +0.10% |
| 10y | since 2005 | Cash | 66% | 3.81% | 3.13% | 4.35% | +0.10% | +0.44% |
| 10y | since 2015 | Cash | 100% | 3.97% | 4.31% | 4.31% | +0.34% | +0.00% |
| 10y | since 2005 | Mortgage | 66% | 6.73% | 6.12% | 8.88% | +0.33% | +1.83% |
| 10y | since 2015 | Mortgage | 100% | 7.38% | 8.37% | 8.37% | +0.99% | +0.00% |
| 20y | all | Cash | 87% | 5.80% | 5.73% | 6.40% | +0.28% | +0.32% |
| 20y | all | Mortgage | 87% | 10.00% | 9.86% | 11.13% | +0.53% | +0.60% |

**Where** is the difference between the selected cells and all cells in the same active months. **When** is the difference between all cells in active months and all cells in every eligible month. Cross-sectional selection (`Where`) stays positive in every era, including since January 2015 when the ONS measures rents in pounds directly. On 10-year and 20-year holds since 2005, sitting in low-yielding cash during skipped months erased the timing gain.

### Trial 2: buy after a fall in the regional index (`regional-fall`)

At purchase month `t`, the rule reads each region's point-in-time index fitted to `sold <= t - 4`. It buys all four property types in any region whose trailing 12-month change is below zero.

- **No purchases before 2005.** Every region rose year-on-year in the point-in-time index across 1996 to 2004. The rule therefore held cash for all 104 eligible months before 2005 and all 122 eligible 20-year holds.
- **Falling regions kept trailing.** Since 2005, the rule bought in 78 of 198 months (5-year holds) and 54 of 138 months (10-year holds). Timing helped leveraged 5-year holds after 2008 (`When` +5.18%, blended 2.03% vs 1.80%). Choosing falling regions hurt in every hold (`Where` -0.97% for 5y cash, -3.19% for 5y mortgage, -0.18% for 10y cash, -0.42% for 10y mortgage).

### Trial 3: buy after listed property firms rise (`reits-up`)

No regional UK residential REIT exists, so the rule uses `IUKP.L` (iShares UK Property UCITS ETF) as a national timing signal. At purchase month `t`, it buys all 40 cells when `IUKP.L`'s month-end close at `t - 1` exceeds its close at `t - 13`. Because `IUKP.L` prices start in January 2009, eligible months start in January 2010 (137 months for 5-year holds, 77 for 10-year holds, none for 20-year holds).

- **Little timing edge, large cash drag.** On 5-year holds, active months beat buying every month by +0.11% (cash) and +0.67% (mortgage). That edge came mostly from London and the South East (+0.38% cash, +1.62% mortgage), consistent with UK REITs' London focus. The other eight regions saw -0.01% (cash) and +0.29% (mortgage). Even in London and the South East, earning 0.59% in cash during skipped months hurt. Blended returns trailed buying at every date by 0.80% (cash) and 0.90% (mortgage).

## What to read with care

- **Pre-2015 rents are back-cast.** ONS rent levels in pounds start in January 2015. Earlier yields in Trial 1 use back-cast series from [property.md](property.md), so the `since 2015` rows are the cleanest check of `yield-spread` selection.
- **UK HPI average prices are a single release.** Trial 1 lags `average` by four months, but `average.csv` is the October 2026 release rather than historical first releases (#4570).
- **REIT coverage is national and short.** `IUKP.L` starts in January 2009 and has Yahoo dividends only from 2013 (#4569), so Trial 3 tests national price return over one post-crisis cycle.
- **Overlapping holds.** The 5-year and 10-year holds overlap heavily, so these 77 to 314 months represent only a few independent cycles.

Each number is in [property-rules.jsonl](property-rules.jsonl).
