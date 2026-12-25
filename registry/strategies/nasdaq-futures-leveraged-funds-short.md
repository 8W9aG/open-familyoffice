# Nasdaq-100 futures when leveraged funds are shorter than usual

Draw `draw-1219234556`: an explore draw for a weekly strategy in the futures market. It suggested `6E`, `MGC`, `HE`, `NQ` and `ZB`. The euro future has 16 strategies on its positions and many more on its rate, and the graph's edge into `MGC` from the five-year yield is tested already (`gold-after-five-year-yield-falls`). No strategy reads the CFTC's Traders in Financial Futures report for the Nasdaq-100 future (`tff.NQ`), so this test takes the idea on leveraged funds' positions from `NQ`'s research report.

## In brief

- **Claim:** Nasdaq-100 futures earn more in the weeks after leveraged funds' net position falls below its three-year mean.
- **Rule:** Each week, hold NQ when leveraged funds' net position in tff.NQ is below its mean over 156 reports, else bills.
- **Result:** Sharpe +0.69 against NQ's +0.88 from 2010 to 2026, with a drawdown of 36% against 40%; candidate.

## The claim

When leveraged funds hold a smaller net position in Nasdaq-100 futures than their mean over the past three years, `NQ` earns more over the next week than in other weeks. So each week, after the CFTC's release, hold `NQ` long when leveraged funds' net position in `tff.NQ` is below its mean over the last 156 reports, and hold bills otherwise.

## The mechanism

Leveraged funds are hedge funds and commodity trading advisers. Many of them follow trends, so they are short or less long after the index fell, when risk premia are high and other investors have sold. A crowded short must be bought back, and the buying pushes the price up. Who loses: the leveraged funds that sold near a low and buy back higher, and anyone who follows their position.

The risk is the other reading. Leveraged funds also hold index futures short against long stock or swap positions (the index basis trade), and that short says nothing about the index's direction. Then the position is not a view and predicts nothing. A result near zero supports this reading.

## The sources

- The idea comes from `NQ`'s research report, `docs/tickers/NQ.md`, section 8 ("Leveraged funds' positions"), with `data_through: 2026-12-10`. The report read the whole history up to that date, so the idea carries hindsight. It counts as a trial, and the spec sets `source` with `sample_end: 2026-12-10`. Only a few days of data come after that date, so the after-source check has too short a span to judge.
- The report names Wang (2003, "Investor sentiment, market timing, and futures returns", #1830) on S&P 500 futures as the source of the mechanism. This run read no page of it, so the thesis gives no sample end or publication date for it. Issue #1830 is open for its review.
- The CFTC's Traders in Financial Futures report. Its history before July 2010 came out on 3 December 2010, so no report is known before then (`registry/datasets/cftc-cot.yaml`). The rule has no signal before December 2010, and its mean of 156 reports needs three more years. So the test starts in about late 2013.

## What the dependency graph says

Section 4 of `docs/tickers/NQ.md` says that the latest build has no usable edge into `NQ`. The draw's suggested edges go into `6E`, `MGC` and `HE`, not `NQ`. So the thesis uses no edge of the graph, and the spec sets no `edges`.

## The exact rule

- Ticker: `NQ`, CME E-mini Nasdaq-100 futures, Yahoo's front month, back-adjusted by ratio at each roll.
- Signal: `cftc-cot` symbol `tff.NQ`, the leveraged funds' net position (`lev_net`, long less short contracts). Each report is read only from its release.
- Score: the z-score of `lev_net` over the last `history: 156` reports, about three years.
- Hold `NQ` long with the whole book when the z-score is below zero, that is when the net position is below its three-year mean. Hold bills otherwise.
- Horizon: weekly.
- Benchmark: `NQ` held all the time.
- The rule and its values are the report's, set before this test. The report says "net position", not a share of open interest, so the rule uses the contracts. No other value or form is tried in this run.

## The result expected, and what refutes it

Expected: `NQ`'s mean weekly return in the weeks held is a little above its mean in the other weeks. The rule holds `NQ` about half the time, so its Sharpe ratio may be near `NQ`'s with a smaller drawdown.

Refuted, as the report says, if `NQ`'s mean return in the weeks held is not above its mean in the other weeks, or if the rule fails the deflated Sharpe ratio. A verdict that is not a candidate also counts against the thesis.

## The test and the result

`uv run python scripts/backtest.py nasdaq-futures-leveraged-funds-short` ran the spec once, on weekly rebalances of daily bars from 2010-12-07 to 2026-12-18 (4,034 periods). No other parameter value or form was tried. The first run failed because the CFTC's reporting API returned HTTP 503 for about 35 minutes. That run did not reach the harness. From `backtests/nasdaq-futures-leveraged-funds-short.json`:

| Measure | The rule | `NQ` held |
| --- | --- | --- |
| Return a year, net | +11.5% | +18.0% |
| Volatility a year | 16.2% | 20.8% |
| Sharpe ratio | +0.69 | +0.89 |
| Maximum drawdown | −35.8% | −39.7% |

- **Verdict: candidate.** The deflated Sharpe ratio is 0.997 over one trial, the drawdown is under the cap of 50%, and the look-ahead oracle was caught. Two checks failed: the excess over the benchmark after costs and tax, because the rule's Sharpe ratio is below `NQ`'s, and StepM on alpha. The FF5 and momentum alpha is +1.6% a year ± 2.6%.
- **The rule held `NQ` 61.5% of the time.** The exposure null puts it at the 55th percentile of random holdings of that size (p = 0.45). Its excess over an exposure-matched buy and hold is about zero. So the timing adds nothing that random timing of the same exposure would not give.
- **The thesis's own test.** `NQ`'s mean daily return was +0.084% on the days held (2,482) and +0.060% on the other days (1,552), a difference of +0.024% with t = 0.57. From December 2013, after the first three years of the signal, the difference is +0.015% with t = 0.27. So the mean in the weeks held is above the mean in the other weeks, which the refutation asked for, but by much less than its error. The rule also passed the deflated Sharpe ratio. So the thesis is not refuted, but it is not supported either: the gain over the other weeks is small enough to be chance.
- **After the source.** The report's `data_through` is 2026-12-10, and only 6 periods come after it, under the 36 needed. So the after-source check can't judge it. The whole test is in the span that the report read.
- **A correction to the thesis.** The thesis said that the signal starts in about late 2013. In fact the TFF history from June 2006 became known all at once on 3 December 2010, so a full window of 156 reports existed from then. The rule first held `NQ` on 2011-06-28.

The candidate verdict comes from the rule's Sharpe ratio over bills, not from beating `NQ`. A book that holds `NQ` about 60% of the time, with a beta of 0.61, earns much of `NQ`'s premium at less risk. That is not evidence that leveraged funds' positions predict the index.

## What it had to do without

- **Futures only.** The TFF report used here leaves out options, and the Nasdaq-100's ETF (QQQ) has no such report. So the position is only part of what leveraged funds hold on the index.
- **No split of the basis trade.** The report can't tell a directional short from a short against long stocks or swaps. The basis trade grew after 2020, so the signal may hold less view than in Wang's sample.
- **Yahoo's front month,** back-adjusted by ratio at each roll, in place of single contracts with a stated roll.
- **One index.** `tff.ES` would give a second test of the same rule. It would be a trial of this unit's family, not new evidence.

## Literature

The thesis cites Wang (2003), which issue #1830 already asks to review, and `NQ`'s research report, which is in the repo. No new literature issue was opened. The run was unattended, so no web source was read.
