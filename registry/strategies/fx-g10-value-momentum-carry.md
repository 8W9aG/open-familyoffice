# G10 currency value, momentum and carry combined by rank, dollar-neutral, quarterly

Draw `draw-1227161627`: a revise draw for a quarterly strategy in the fx market, on `fx-g10-value-momentum`. This unit is trial 2 in the family `fx-g10-value-momentum`. This thesis was written before any test.

## In brief

- **Claim:** G10 currencies that rank high on value, momentum and carry together beat those that rank low, by enough to beat bills.
- **Rule:** Each quarter, hold seven dollar-quoted G10 currencies long or short by the distance of their summed ranks from the mean, half the capital on each side.
- **Result:** Sharpe +0.36 and +3.0% a year, against bills' +1.5% a year, from 2008 to 2026, with a drawdown of 8%; rejected.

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

## The result

The test: `scripts/backtest.py fx-g10-value-momentum --family`, on Yahoo's daily FX, with each currency's three-month rate gap as carry, quoted spreads, IBKR's FX commission, and idle cash at the three-month bill rate. The book trades from 2008-10-02 to 2026-12-25 (4,752 periods). The returns are net of costs and before tax: the book holds shorts, which the tax rules here don't cover.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.680 against the level 0.95, over the family's 2 trials. StepM does not reject a zero alpha at a family-wise error of 10%. The excess over bills has a one-sided p of 0.19, against a level of 10%.

| Metric | This unit, net | The parent, net | Bills |
| --- | --- | --- | --- |
| Total | +68.6% | −6.9% | +30.3% |
| A year | +2.9% | −0.4% | +1.5% |
| Volatility | 4.8% | 6.2% | 0.1% |
| Sharpe ratio | +0.34 | −0.27 | — |
| Max drawdown | −8.5% | −29.6% | 0.0% |

Costs came to 2.5% of capital over the run, 4% of the Sharpe ratio before costs. The alpha against the Fama–French five factors with momentum is +1.1% a year, with a standard error of 1.1%. The beta to the stock market is 0.05.

**After the source.** The mean excess over bills was 0.023% a period in the 737 periods to 2011-07-31, and 0.003% a period in the 4,015 periods after it. That is near 0.7% a year after the source, still above zero.

**The two repairs worked.** The mean absolute net dollar position is 0.01 of capital, against the parent's 0.54. The carry leg earned 0.3% a year, where the parent's lost 0.39%.

**The thesis did not hold.** The mean return beat bills, and the mean excess after the source is above zero. But the deflated Sharpe ratio is under the level, which the thesis named as a refutation.

### Where the excess came from

These splits were made after the test, on the same data. They explain the result, and they are not trials to choose from. Each figure is the mean excess over bills a year, net of costs, with its Sharpe ratio. Each rank alone is the same rule with the other two ranks left out.

| Span | All three ranks | Value alone | Momentum alone | Carry alone |
| --- | --- | --- | --- | --- |
| From 2008-10-02 | +1.5% (0.32) | +1.3% (0.25) | −0.0% (−0.01) | +0.7% (0.12) |
| From 2009-01-02 | +0.9% (0.21) | +0.5% (0.14) | −0.5% (−0.13) | +1.2% (0.27) |
| From 2011-08-01 | +0.7% (0.18) | +0.5% (0.15) | −0.4% (−0.11) | +0.7% (0.17) |

- **One quarter made much of it.** In the last quarter of 2008, only three currencies had five years of prices. The book was long the yen (28%) and the franc (22%), and short the Canadian dollar (50%). It earned 12 points over bills in those three months, of 28 points in the whole run. Without that quarter, the Sharpe ratio is 0.21. All seven currencies were in the book only from April 2011.
- **Momentum earned nothing again,** in the paper's form and with one quote for all currencies. So the parent's mixed quotes did not cause its momentum loss.
- **The ranks diversify a little.** The daily correlations of the three books are −0.12 (value and momentum), −0.08 (value and carry) and −0.22 (momentum and carry). But the combination did not beat its best part: from 2009 its Sharpe ratio is below that of carry alone.
- **The last period is incomplete.** On 2026-12-25, the store had no close yet for EURUSD, JPYUSD and CHFUSD, so the harness left those three shorts out of that one period (#4547). It added 0.2% to the total and changes no conclusion.

The family rerun gave the parent's record 2 trials. Its verdict did not change.

## What it did without

- **The real exchange rate.** The value rank uses the nominal five-year change, because a rule can't read a CPI bound to each ticker. It is recorded under `wanted`.
- **Three of the ten currencies.** SEK, NOK and DKK are not registered in dollars. They are recorded under `wanted`.
- **The years before 2008,** and a full cross-section before April 2011.

## Literature issues opened

None. Both sources are reviewed already (`docs/literature/value-momentum-everywhere.md` and `docs/literature/carry.md`).
