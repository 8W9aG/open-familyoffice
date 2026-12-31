# Index futures while US output is below its trend and rising again

Draw `draw-1231220015`: a revise draw for a quarterly strategy in the futures market, on `index-futures-output-gap`. This thesis was written before any test.

## The claim

`index-futures-output-gap` held E-mini S&P 500 (`ES`) and E-mini Nasdaq-100 (`NQ`) futures in the quarters that started with US output below its trend. It was rejected: Sharpe +0.28 against +0.41 for the two futures held. Its write-up names two faults:

- **It bought while the slump was still under way.** It entered in April 2001 and January 2008, and took most of both falls.
- **Its measure of trend moved with the slump.** The mean of ten years of two-year changes falls after a deep slump. Output can then look above trend for years, which may be why the rule stayed out from 2011 to 2016.

This revision mends each fault with one change. It holds the two futures only when output is below trend **and rose over its last three months**. It also takes the median of the ten years in place of the mean. The claim is that this rule has a higher net Sharpe ratio than the two futures held all the time.

## The mechanism

When output is below its trend, investors can bear less risk, and they ask for a higher return to hold stocks. While output still falls, that required return is still rising. A rising required return pushes prices down, so the buyer who comes early takes a loss first. Once output turns up, the required return is high and has begun to fall, so the buyer earns both the premium and the rise in prices. Who loses: the investors who sold in the slump and wait until output is back at its trend before they buy again.

A slump of two years fills under a quarter of a ten-year window. It pulls the mean of the window down by its depth, but it moves the median only by a few places.

## The sources

- **Main source:** Cooper, I. and Priestley, R. (2009), "Time-Varying Risk Premiums and the Output Gap", *The Review of Financial Studies* 22(7). The [project's review](../../docs/literature/review-4466.md) is partial: it read the abstract and a secondary account. That account gives a sample of 1948 to 2005, which the review marks as unverified, so no sample end is given here. `published: 2009`.
- **The turn:** Lustig, H. and Verdelhan, A. (2012), "Business Cycle Variation in the Risk-Return Trade-Off", *Journal of Monetary Economics* 59(S), S35–S49. **Only the abstract was read**, because no copy of the text could be fetched. It says that expected returns on stocks, adjusted for volatility, are much higher in recessions than in expansions. It tests strategies that "buy or sell shortly after business cycle turning points that are identifiable in real time", held for up to a year. It does not say in the abstract that returns are low early in a recession. That step is this thesis's own.
- **The evidence against it:** [Welch and Goyal's review of equity-premium predictors](../../docs/literature/welch-goyal-equity-premium.md) finds that most predictors fail out of sample.
- **The parent's write-up.** Both changes come from it, after its test, so they carry hindsight of 2001, 2008 and 2011 to 2016. The spec counts this unit as a second trial in the parent's family. No span of the backtest is free of that hindsight, not even the one after 2009.
- **What the project has tested:** `fx-dollar-industrial-production-trend` made a similar repair for the dollar, with a gate on price, and was rejected. `spy-growth-trend-timing` leaves `SPY` when output falls and its price trend is down. This rule also stays out when output falls, but it reads no price.

**The dependency graph.** `ES` has no research report. The report on [`NQ`](../../docs/tickers/NQ.md) says that the latest build has no usable edge. The thesis uses no edge.

## The exact rule

- **Tickers:** `ES` and `NQ`, Yahoo's continuous front months, back-adjusted by the harness.
- **Output:** FRED's `INDPRO`, US industrial production, monthly and seasonally adjusted, as known at the bar.
- **Below trend:** the change in `INDPRO` over its last 24 monthly values is below the median of that change over the last 120 monthly values.
- **Rising again:** the change in `INDPRO` over its last 3 monthly values is above 0.
- **Position:** at the start of each quarter, hold `ES` and `NQ` in equal shares if both are true. Otherwise hold bills.
- **Benchmark:** the default, the two futures bought and held, and 1/N of them.
- The 24 and the 120 are the parent's. The 3 is the length of the holding period, one quarter. None was searched, and no other value will be tried.

## The result expected, and what refutes it

- **Expected:** in the market in about a third of the quarters, with a smaller largest loss than the parent's 56%, and a Sharpe ratio a little above that of the two futures held.
- **Refuted** if the net Sharpe ratio is not above that of the two futures held, or if the rule fails the deflated Sharpe ratio over the family's two trials. Also refuted if the mean excess over the benchmark after 2009 is not above 0.
- **Weaknesses known before the test:** output rose in early 2002 while stocks fell until October, so the rule may take that fall. Three months of `INDPRO` are noisy, and a storm or a strike can turn the sign. With fewer quarters held than the parent, the test has even less power. A rule in bills most of the time also gives up the long rise of stocks.
