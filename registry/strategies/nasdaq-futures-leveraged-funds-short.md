# Nasdaq-100 futures when leveraged funds are shorter than usual

Draw `draw-1219234556`: an explore draw for a weekly strategy in the futures market. It suggested `6E`, `MGC`, `HE`, `NQ` and `ZB`. The euro future has 16 strategies on its positions and many more on its rate, and the graph's edge into `MGC` from the five-year yield is tested already (`gold-after-five-year-yield-falls`). No strategy reads the CFTC's Traders in Financial Futures report for the Nasdaq-100 future (`tff.NQ`), so this test takes the idea on leveraged funds' positions from `NQ`'s research report.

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
