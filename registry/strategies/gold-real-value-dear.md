# Gold unless its real price is dear

Draw `draw-1211193709`: a revise draw for a quarterly strategy in the commodities market, on `gold-real-value`. It is the third trial in the `gold-real-value` family. This thesis was written before any test.

## What failed before

The family has two trials. Both hold GLD only when gold is cheap in real terms, and bills otherwise:

- `gold-real-value`: GLD's 5-year return below CPI's 5-year change. Rejected, Sharpe +0.39 against GLD's +0.47 from 2010.
- `gold-real-value-zscore`: the z-score of GLD's price over CPI, on 1,260 daily bars, below zero. Rejected, Sharpe +0.27 against GLD's +0.38 from 2010.

Both write-ups name the same cause. Gold's real price was above its 5-year mean for most of the sample. So each rule held gold about a quarter of the time and missed most of gold's rises.

## The claim

The two rules read Erb and Harvey's claim too strongly. The claim is that a high real price comes before *below-average* real returns, not before losses. A rule that is in bills whenever the real price is above its mean gives up gold's average return in all of those quarters. This revision turns the rule around: hold GLD by default, and hold bills only when gold is dear, that is, when its real price is more than one standard deviation above its trailing 5-year mean. This earns more per unit of risk than holding GLD, because it steps out only in the quarters when gold's later return is lowest.

## The mechanism

As in `gold-real-value.md`. Over long periods an ounce of gold buys a roughly constant basket of goods. When the real price is far above its usual level, as after a run of fear buying, the later real return tends to be low. The ones who lose to the rule are buyers who pay the highest real prices for gold. The revision only changes which quarters count as "far above".

## The sources

- Erb, C. B. and Harvey, C. R. (2013). The golden dilemma. *Financial Analysts Journal* 69(4), 10–42. NBER working paper w18706, January 2013. As before, only its abstract and indexed summaries were read: a real gold price above its historical average suggests below-average real returns over the next 10 years. The source states no sample end that was read, so the spec gives only the year it was published, 2013, as the two earlier trials do. Issue #1075 holds its review. No new source is cited, and this run reads no external pages.

## What the dependency graph says

GLD has no research report in `docs/tickers/`, and the committed graph `registry/graphs/all.json` lists GLD as a member without edges. The rule uses no graph edge.

## The exact rule

- Ticker: `GLD`, from Yahoo Finance. Deflator: FRED's `CPIAUCSL`, read on GLD's bars as known at each bar (#1074).
- Horizon: quarterly. The rule acts at the start of each quarter.
- Signal: hold GLD when `zscore(ratio(price, series(fred.CPIAUCSL)), window) < $dear`, with `window: 1260` daily bars (about 5 years, as in both earlier trials) and `dear: 1`.
- Sizing: GLD's whole book when the signal holds, bills otherwise.
- Benchmark: the default, GLD bought and held.
- Family: `gold-real-value`.

The only change from `gold-real-value-zscore` is the line, from 0 to +1. One standard deviation is a round level chosen before the test, not tuned. No other level is tried in this trial.

## The result expected, and what refutes it

Expected: a Sharpe ratio above GLD's and a smaller drawdown, from being out of gold after its spikes in 2011, 2020 and 2024–2026, with a return close to GLD's.

Refuted if its Sharpe ratio is below GLD's, or its mean excess over GLD after costs and tax is at or below zero, or the deflated Sharpe ratio over the family's three trials is below the harness's level. A spike in the real price is also gold's strongest trend. If the rule steps out of gold during its runs and misses their rest, that counts against the thesis.
