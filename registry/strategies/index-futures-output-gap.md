# Index futures while US output is below its trend

Draw `draw-1227045459`: an explore draw for a quarterly strategy in the futures market. This thesis was written before any test.

## The claim

US stocks earn more over bills when US output is low against its trend than when it is high. A rule that holds E-mini S&P 500 (`ES`) and E-mini Nasdaq-100 (`NQ`) futures only in the quarters that start with output below trend has a higher Sharpe ratio than holding the two all the time.

## The mechanism

When output is below its trend, incomes are under pressure and investors can bear less risk. They then ask for a higher return to hold stocks. When output is above trend, they are confident and accept a low return. Who loses: the investors who sell stocks in a slump because they can't carry the risk, and who buy them back in a boom. The rule takes the risk that they pass on.

## The sources

- **Main source:** Cooper, I. and Priestley, R. (2009), "Time-Varying Risk Premiums and the Output Gap", *The Review of Financial Studies* 22(7). Only summaries of the abstract were read, because the text is behind a paywall. They say that the output gap is a strong predictor of US stock returns in sample and out of sample, and that it also predicts returns in other G7 countries. The pages read give no sample end, so none is given here. `published: 2009`.
- **The measure of the gap:** Hamilton, J. D. (2018), "Why You Should Never Use the Hodrick-Prescott Filter", *The Review of Economics and Statistics* 100(5). It proposes to read a cycle as the part of a series that its values of two years before don't explain. It notes that the plain two-year change is a simple form of that. It is cited from general knowledge, and it was not read for this unit.
- **The evidence against it:** [Welch and Goyal's review of equity-premium predictors](../../docs/literature/welch-goyal-equity-premium.md) finds that most predictors fail out of sample.
- **What the project has tested:** `spy-growth-trend-timing` leaves `SPY` when industrial production falls and the price trend is down. That is close to the opposite bet: it sells in a slump, and this rule buys. `fx-dollar-industrial-production` reads the same series for the dollar. No unit reads an output gap for stocks.

**The dependency graph.** `ES` has no research report. The report on [`NQ`](../../docs/tickers/NQ.md) is the only one of the two. The thesis uses no edge.

## The exact rule

- **Tickers:** `ES` and `NQ`, Yahoo's continuous front months, back-adjusted by the harness.
- **Output:** FRED's `INDPRO`, US industrial production, monthly and seasonally adjusted, as known at the bar.
- **Gap:** the change in `INDPRO` over its last 24 monthly values, less the mean of that change over the last 120 monthly values. The mean stands in for trend growth, so the gap needs no fit on later data.
- **Position:** at the start of each quarter, hold `ES` and `NQ` in equal shares if the gap is below 0. Otherwise hold bills.
- **Benchmark:** the default, the two futures bought and held, and 1/N of them.
- The two years come from Hamilton, and the ten years are the window that `fx-dollar-industrial-production` uses for trend growth. Neither was searched.

## The result expected, and what refutes it

- **Expected:** in the market in about half of the quarters, with a Sharpe ratio a little above that of the two held. The gap turns negative only once a slump is under way, so the rule should catch the recoveries after 2002, 2009 and 2020.
- **Refuted** if the net Sharpe ratio is not above that of the two futures held, or if the rule fails the deflated Sharpe ratio. Also refuted if the mean excess over the benchmark after 2009 is not above 0.
- **Weaknesses known before the test:** the sample has only about 100 quarters and three slumps. Output also falls below trend while stocks are still falling, so the drawdowns of 2001 to 2002 and 2008 may be caught in full. The long rise of stocks in a steady economy may be missed.
