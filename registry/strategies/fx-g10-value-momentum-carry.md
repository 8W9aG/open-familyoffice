# G10 currency value, momentum and carry combined by rank, dollar-neutral, quarterly

Draw `draw-1227161627`: a revise draw for a quarterly strategy in the fx market, on `fx-g10-value-momentum`. This unit is trial 2 in the family `fx-g10-value-momentum`. This thesis was written before any test.

## The claim

Rank seven G10 currencies, each quoted in US dollars, on five-year value, on 12-1 momentum and on carry. Add the three ranks. A book that is long the currencies above the mean and short those below it, in proportion to the distance, earns more than three-month Treasury bills after costs.

## What failed before, and what this changes

`fx-g10-value-momentum` lost money. Its write-up measured four causes, and this revision addresses two of them:

- **The mixed quotes made a dollar bet.** The parent ranked USDJPY, USDCAD and USDCHF beside EURUSD, GBPUSD, AUDUSD and NZDUSD. So its rank compared the dollar with some currencies, and other currencies with the dollar. Its mean absolute net dollar position was 0.54 of capital. Here each currency has the same quote (JPYUSD, CADUSD and CHFUSD in place of the inverse pairs). So a rank compares currencies, and the two equal sides cancel the dollar.
- **The book paid carry.** The parent's carry leg lost 0.39% a year, and was negative in two quarters of three. Neither of its two signals reads the interest rate. Here carry is the third rank, so a cheap or rising currency with a low rate gets a smaller position, or none.

It leaves the other two causes as they are. Momentum earned nothing in the parent's sample, and value and momentum were almost uncorrelated there, not strongly negative as in the source. This unit keeps momentum: to drop the leg that lost would fit the rule to the test, and `fx-g10-value-sort` already tests value alone.

**What was known before this test.** Other units have shown how related rules did on most of the same years. `fx-g10-value-sort` (value alone, dollar quotes) has a Sharpe ratio of +0.33. `g10-fx-carry` (carry alone, mixed quotes) has +0.11, and `fx-g10-momentum-1m-sort` (one-month momentum, dollar quotes) has −0.20. So the choice to add carry is not blind to this sample. The family's count of 2 trials understates the search, and a good result needs that caution.

## The mechanism

- **Value.** Over years, a currency that fell far tends to recover toward purchasing power parity. Those who extrapolate its fall lose.
- **Momentum.** Policy cycles and capital flows move over several quarters, and prices take them in slowly. Those who anchor to the old price lose.
- **Carry.** High-rate currencies do not fall by their rate gap on average. The gain is pay for the risk that they fall together when volatility jumps. Hedgers and official holders of low-rate currencies pay it.

The three have different bad times. Carry loses in a sudden unwind, value while a trend runs on, and momentum at a turn. One book of summed ranks also nets opposite signals before it trades, which three separate books do not.

## The sources

- **Main source:** Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. It gives the value and momentum signals and the rank weights. Its currency factors have Sharpe ratios of 0.44 (value), 0.32 (momentum) and 0.69 (both), gross of costs, on 10 currencies from 1979. The sample ends in July 2011 (sample end 2011-07-31), and the paper was published in 2013.
- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. and Vrugt, E. B. (2018). Carry. Reviewed in `docs/literature/carry.md`. It gives the carry signal, the short-rate gap. Its currency carry factor has a Sharpe ratio of 0.68, gross of costs, on data to September 2012.

The harness splits the sample at the main source's end. The 14 months from there to September 2012 are still inside the carry paper's sample.

## What the dependency graph says

The reports on `AUDUSD`, `EURUSD`, `CADUSD` and `USDCHF` in `docs/tickers/` say that the latest build has no usable edge into any of them. `GBPUSD`, `NZDUSD` and `JPYUSD` have no report, and the report on `USDCHF` covers `CHFUSD`'s inverse. The rule uses no edge from the graph.

## The exact rule

- **Tickers:** EURUSD, GBPUSD, AUDUSD, NZDUSD, JPYUSD, CADUSD and CHFUSD. Each earns or pays its two currencies' three-month rate gap.
- **Horizon:** quarterly, on daily bars.
- **Score:** the sum of three percentile ranks across the tickers, each with the same weight:
  1. value: minus the spot return over the last 1,260 bars (`value_window`).
  2. momentum: the spot return over 231 bars that end 21 bars ago (`mom_window`, `skip`).
  3. carry: the currency's three-month rate less the dollar's, as known at the bar.
- **Sizing:** `weights: score`, `side: long_short`, with no `top`. Each currency's weight is in proportion to its score's distance from the mean score. Half of the capital is long and half short.
- **Benchmark:** cash, three-month bills.

The windows and weights are the parent's. The equal weight on carry is the plain choice, and no other weight will be tried in this unit.

## The result expected, and what refutes it

Expected: a small positive excess return over bills, with a Sharpe ratio of 0.1 to 0.4, a smaller drawdown than the parent's 30%, and a positive carry leg.

Refuted if the mean return after costs is at or below the bill rate, or if the mean excess after 2011-07-31 is at or below 0, or if the deflated Sharpe ratio is below the harness's level.
