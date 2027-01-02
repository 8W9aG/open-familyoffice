# Long the cheapest and short the dearest of coffee, sugar and cocoa against five years ago

Draw `draw-0102104039`: a revise draw for `perennial-softs-five-year-value`, a quarterly strategy in the futures market. This is the third trial in the `perennial-softs-five-year-value` family, not a replacement of the earlier units. This thesis was committed before any spec or backtest was run.

## In brief

- **Claim:** Going long the cheapest and short the dearest of coffee, sugar and cocoa against five years ago beats bills with lower drawdown.
- **Rule:** Each quarter, rank KC, SB and CC by their 4.5-to-5.5-year value ratio and hold the cheapest long and dearest short in equal halves.
- **Result:** -4.5% a year against bills' +1.8% a year from 2005 to 2026, Sharpe -0.14, drawdown 90.5%, DSR 0.063; rejected.

## The claim

Both earlier trials in this family (`perennial-softs-five-year-value` and `perennial-softs-value-turning`) were long-only time-series rules on ICE coffee (`KC`), sugar (`SB`), and cocoa (`CC`), and both were rejected (Sharpe +0.20 and +0.27, with drawdowns of 53% and 44%). Ranking the three perennial softs cross-sectionally each quarter by their five-year value ratio—holding the cheapest one long and the most expensive one short in equal halves against three-month Treasury bills—captures both sides of the multi-year supply cycle, removes shared commodity-cycle and US-dollar beta, and earns a positive net Sharpe ratio over bills with a smaller drawdown than either long-only sibling.

## The mechanism

- **What failed before.** The two prior units held only the long side when a soft was cheap relative to its own price five years earlier. Because they never shorted expensive, over-planted crops and remained net long softs during broad commodity bear markets (such as 2011–2020), they carried high volatility (15.7% to 19.8%) and deep drawdowns (44% to 53%), and failed the deflated Sharpe ratio. Both write-ups noted that Asness, Moskowitz and Pedersen (2013) rank commodities *cross-sectionally* rather than trading each against its own past alone.
- **Why long-short cross-sectional value should help.** Coffee, cocoa, and sugar cane are perennial crops with three-to-six-year planting and replanting lags. At any given quarter, one crop may be near a post-boom supply glut (expensive relative to five years ago, attracting new acreage) while another is near a post-bust supply deficit (cheap relative to five years ago, after years of under-investment). Going long the cheapest and short the most expensive captures mean reversion on both ends of the cobweb while cancelling common dollar, inflation, and emerging-market demand shocks that move all three softs together.
- **Who loses.** Producers and commercial hedgers locking in prices after multi-year rallies or slumps, and trend-chasing speculators extrapolating the past five-year move.
- **Why it may still fail.** A cross-section of only three commodities has far less diversification than Asness, Moskowitz and Pedersen's 27-commodity universe. An idiosyncratic supply shock in one crop (such as a Brazilian frost in coffee or West African crop disease in cocoa) can cause the short leg to spike violently even when it already looks expensive on a five-year ratio, and Yahoo's unadjusted continuous front-month series carry roll jumps.

## The sources

- Main source: Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and Momentum Everywhere", *Journal of Finance* 68(3), 929–985 (`docs/literature/value-momentum-everywhere.md`). The paper defines commodity value as the log of the average spot price 4.5 to 5.5 years ago over today's price and constructs a zero-cost cross-sectional long-short factor across 27 commodities (Sharpe 0.31 in Table I). Its sample ends on `2011-07-31` and it was published in `2013`. The spec sets `sample_end: 2011-07-31` and `published: 2013`, matching the family.

No web search was used. The source is already reviewed in `docs/literature/`.

## What the dependency graph says

The latest build has no usable edge for `SB` (`docs/tickers/SB.md`, section 4), and no ticker reports exist for `KC` or `CC`. The 2020-01-01 build lists short-horizon daily edges (1–4 day lags) into `KC` and `CC`; a quarterly five-year value rule uses none of them, so this thesis neither agrees nor disagrees with those edges.

## The exact rule

- **Tickers:** `KC` (ICE coffee), `SB` (ICE sugar), and `CC` (ICE cocoa) continuous front-month futures.
- **Rebalance:** quarterly, on daily bars.
- **Score:** five-year value ratio, `ratio(mean(lag(price, value_near), value_window), price)`, where `value_near = 1134` bars and `value_window = 252` bars (the mean close from roughly 4.5 to 5.5 years ago divided by today's close).
- **Sizing:** `side: long_short`, `weights: equal`, `top: 1` (50% of the book long the highest-value/cheapest soft and 50% short the lowest-value/most-expensive soft).
- **Benchmark:** `cash` (three-month Treasury bills), matching a dollar-neutral long-short factor.
- **Family:** `perennial-softs-five-year-value` (third trial in the family).
- **Parameters:** `value_near: 1134`, `value_window: 252` (from the source and parent), and `top: 1` (the only non-overlapping long-short choice for three tickers). No parameter was tuned.

## The result expected, and what refutes it

Expected: a positive net Sharpe ratio over three-month bills (above the parent's +0.20), a maximum drawdown well below the parent's 53% (and under the 50% cap), and a positive excess return after `2011-07-31`.

Refuted if the net Sharpe ratio over bills is at or below zero, if the maximum drawdown is at or above 50%, if the post-2011 span shows no edge over bills, or if the harness rejects the rule (including failing the deflated Sharpe ratio over three family trials).

## The test

`uv run python scripts/backtest.py perennial-softs-five-year-value-ls --family` ran the pure-YAML spec on Yahoo's continuous front-month `KC`, `SB`, and `CC` series from `2005-10-04` to `2026-12-30` (`5,339` daily periods). One parameter set (`value_near: 1134`, `value_window: 252`, `top: 1`) was tested, with no search.

The family (`perennial-softs-five-year-value`) now has three trials. Rerunning the two long-only siblings through `2026-12-30` (`5,339` periods) left both verdicts at `rejected`: `perennial-softs-five-year-value` returned `+3.9%` a year (Sharpe `+0.20`, drawdown `53.1%`, DSR `0.514`), and `perennial-softs-value-turning` returned `+5.2%` a year (Sharpe `+0.27`, drawdown `44.3%`, DSR `0.658`).

## The result

**Rejected.** The strategy lost `-4.5%` a year (`-62.4%` total) net of costs and before tax, far below three-month bills' `+1.8%` a year (`+46.3%` total). Annualised volatility was `24.1%` (higher than either long-only sibling), the Sharpe ratio was `-0.14`, the Sortino ratio was `-0.19`, and the maximum drawdown was `90.5%`.

- **Gating checks.** The rule passed `look-ahead oracle`, `position` (`101.58%` mean gross exposure), `regulated venues`, and `crisis windows`, and failed every performance and risk gate:
  - `deflated Sharpe ratio`: `0.063` against `0.95` over `3` trials.
  - `StepM`: did not reject zero alpha at a `10%` family-wise error rate.
  - `excess after costs and tax`: monthly Sharpe over bills beat the benchmark by `-0.0882` (one-sided `p = 0.7399` over `255` months; per-period gap `-0.008979`, mean excess `-0.000137`).
  - `maximum drawdown`: `90.5%`, far above the `50%` cap.
  - `pool candidate`: failed (`5,339` in-market periods, null `p = 0.528` vs `0.05`, in-market PSR `0.257` vs `0.95`).
- **Tail blow-up in 2024.** Although the long-short spread posted large gains in some years (`+65.8%` in 2010, `+50.7%` in 2014, `+16.4%` in 2026), an unhedged short leg in a three-commodity cross-section proved catastrophic during an extreme idiosyncratic supply shock: the rule lost **`-84.9%` in 2024 alone** (and `-30.4%` in 2008, `-33.8%` in 2018), confirming the short-squeeze risk flagged in the pre-test thesis.

## Did the thesis hold?

**Refuted on every criterion.** Instead of lowering volatility and drawdown relative to the long-only siblings, shorting the most expensive perennial soft raised volatility to `24.1%`, deepened maximum drawdown to `90.5%`, turned the Sharpe ratio negative (`-0.14`), and was rejected by the harness.

**After the source.** Split at `2011-07-31` (end of Asness, Moskowitz and Pedersen's sample), the `after the source` check failed over `3,878` subsequent periods with a Sharpe ratio of `-0.27` and a mean excess return of `-0.034%` a period.

## What it had to do without

- **Back-adjusted continuous futures (`norgate-futures`, in `wanted`).** Yahoo's unadjusted front-month series carry roll jumps in both the five-year value ratio and the realised returns, and start in 2000 rather than the 1970s.
- **Broader commodity cross-section.** Ranking 3 softs puts 50% of the book into a single short commodity; Asness, Moskowitz and Pedersen diversify across 27 commodities so one crop shock cannot wipe out the book.

## Literature issues

None opened. Asness, Moskowitz and Pedersen (2013) is already reviewed in `docs/literature/value-momentum-everywhere.md`.
