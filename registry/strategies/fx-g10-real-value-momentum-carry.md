# G10 currency real value, momentum and carry combined by rank, dollar-neutral, quarterly

Draw `draw-1231021539`: a revise draw for a quarterly strategy in the fx market, on `fx-g10-value-momentum-carry`. This unit is trial 3 in the family `fx-g10-value-momentum`. This thesis was written before any test.

## In brief

- **Claim:** G10 currencies that rank high on five-year real value, momentum and carry together beat those that rank low, by enough to beat bills.
- **Rule:** Each quarter, hold seven dollar-quoted G10 currencies long or short by the distance of their summed ranks from the mean, half the capital on each side.
- **Result:** Sharpe +0.27 and +2.8% a year, against bills' +1.9% a year, from 2004 to 2026, with a drawdown of 9%; rejected.

## The claim

Rank seven G10 currencies, each quoted in US dollars, on the five-year change in their real exchange rate, on 12-1 momentum and on carry. Add the three ranks. A book that is long the currencies above the mean and short those below it, in proportion to the distance, earns more than three-month Treasury bills after costs.

## What failed before, and what this changes

`fx-g10-value-momentum-carry` beat bills by 1.5% a year, but its deflated Sharpe ratio was 0.680 against the level 0.95. Its write-up names two weaknesses in the value rank, and this revision changes that rank only:

- **The value rank was nominal.** The source measures currency value as the five-year spot change less the change in relative consumer prices. The parent left the prices out, because no rule could read a price index for each currency. So a low-inflation currency, such as the yen or the franc, looked dear when only its nominal rate had risen. That lean also repeats the carry rank, which shorts the same low-rate currencies. Here the value rank reads the Bank for International Settlements' (BIS) real broad effective exchange rate of each currency, which holds the relative prices.
- **The first quarters had few currencies.** The nominal rank needs five years of Yahoo's prices for each pair, so the parent's book held only three currencies in the last quarter of 2008. That quarter earned 12 of the run's 28 points over bills. The BIS series start in January 1994. So a currency enters the sort when its price has a year of history for momentum, and more currencies are in the book from its start.

Everything else stays as in the parent: the momentum and carry ranks, the equal weights, the sizing, the horizon and the benchmark.

**What was known before this test.** The parent's write-up splits its result by rank. On nominal value alone, its Sharpe ratio was 0.25, on carry alone 0.12, and on momentum alone −0.01. Momentum has now failed twice, and this unit keeps it: to drop it now would fit the rule to the test. `eurusd-carry-real-value`, which gated one pair's carry on a real five-year change, was rejected with a Sharpe ratio of −0.23. The change to real value comes from the source and from the parent's `wanted` list, not from a test of it. No real-value sort across currencies has been tested here. The family's count of 3 trials still understates the search on these years.

## The mechanism

- **Real value.** A currency that has lost much of its real value makes its country's goods cheap. Trade and capital flows then pull the real rate back over years. Those who extrapolate the fall lose. A nominal fall that only matches higher inflation gives no such pull, so the nominal rank holds noise that the real rank leaves out.
- **Momentum.** Policy cycles and capital flows move over several quarters, and prices take them in slowly. Those who anchor to the old price lose.
- **Carry.** High-rate currencies do not fall by their rate gap on average. The gain is pay for the risk that they fall together when volatility jumps. Hedgers and official holders of low-rate currencies pay it.

## The sources

- **Main source:** Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. It gives the real value signal, the momentum signal and the rank weights. The sample ends in July 2011 (sample end 2011-07-31), and the paper was published in 2013.
- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. and Vrugt, E. B. (2018). Carry. Reviewed in `docs/literature/carry.md`. It gives the carry signal.
- Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2017). Currency value. *Review of Financial Studies* 30(2), 416–441. Only its abstract was read. It says that "real exchange rates have predictive power for the cross-section of currency excess returns", and that an adjustment for productivity and other fundamentals makes that power "considerably stronger". This unit has no such adjustment.

**One departure from the source.** The source's real rate is bilateral, against the dollar. The BIS rate is effective: it is against a basket of each currency's trading partners. So a currency whose basket is mostly the dollar, such as the Canadian dollar, moves less in it when the dollar moves against all others. FRED's bilateral route is closed: its consumer price series for Japan, the UK, Canada, Switzerland, Australia and New Zealand stopped between 2021 and 2025.

## What the dependency graph says

The reports on `AUDUSD`, `EURUSD`, `CADUSD` and `USDCHF` in `docs/tickers/` say that the latest build has no usable edge into any of them. `GBPUSD`, `NZDUSD` and `JPYUSD` have no report, and the report on `USDCHF` covers `CHFUSD`'s inverse. The rule uses no edge from the graph.

## The exact rule

- **Tickers:** EURUSD, GBPUSD, AUDUSD, NZDUSD, JPYUSD, CADUSD and CHFUSD. Each earns or pays its two currencies' three-month rate gap.
- **Horizon:** quarterly, on daily bars.
- **Score:** the sum of three percentile ranks across the tickers, each with the same weight:
  1. real value: minus the change in the currency's BIS real broad effective exchange rate over its last 60 monthly values (`value_months`), as known at the bar.
  2. momentum: the spot return over 231 bars that end 21 bars ago (`mom_window`, `skip`).
  3. carry: the currency's three-month rate less the dollar's, as known at the bar.
- **Sizing:** `weights: score`, `side: long_short`, with no `top`. Each currency's weight is in proportion to its score's distance from the mean score. Half of the capital is long and half short.
- **Benchmark:** cash, three-month bills.

The five years are the source's and the parent's. No other window or weight will be tried in this unit.

## The result expected, and what refutes it

Expected: a small positive excess return over bills, with a Sharpe ratio of 0.1 to 0.4, and less of the total from one quarter than in the parent. The deflated Sharpe ratio will probably stay below its level, because the effect is small and the family has three trials.

Refuted if the mean return after costs is at or below the bill rate, or if the mean excess after 2011-07-31 is at or below 0, or if the deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py fx-g10-real-value-momentum-carry`, on Yahoo's daily FX and the BIS real effective rates from FRED, with each currency's three-month rate gap as carry, quoted spreads, IBKR's FX commission, and idle cash at the three-month bill rate. The book trades from 2004-10-04 to 2026-12-30 (5,785 periods). The returns are net of costs and before tax: the book holds shorts, which the tax rules here don't cover.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.448 against the level 0.95, over the family's 3 trials. StepM does not reject a zero alpha at a family-wise error of 10%. The excess over bills has a one-sided p of 0.19, against a level of 10%.

| Metric | This unit, net | Bills |
| --- | --- | --- |
| Total | +84.0% | +50.4% |
| A year | +2.8% | +1.9% |
| Volatility | 4.0% | 0.2% |
| Sharpe ratio | +0.26 | — |
| Max drawdown | −9.1% | 0.0% |

Costs came to 4.7% of capital over the run, 6% of the Sharpe ratio before costs. The alpha against the Fama–French five factors with momentum is +0.5% a year, with a standard error of 0.8%. The beta to the stock market is 0.04.

**After the source.** The mean excess over bills was 0.006% a period in the 1,772 periods to 2011-07-31, and 0.003% a period in the 4,013 periods after it. That is near 0.7% a year after the source, still above zero.

**The thesis did not hold.** The mean return beat bills, and the mean excess after the source is above zero. But the deflated Sharpe ratio is under the level, which the thesis named as a refutation.

### Did the real rate help?

No. These splits were made after the test, on the same data. They explain the result, and they are not trials to choose from. Each figure is the mean excess over bills a year, net of costs, with its Sharpe ratio. The parent's figures come from its record and its write-up.

| Span | This unit | The parent | Real value alone | Nominal value alone |
| --- | --- | --- | --- | --- |
| From 2008-10-02 | +1.2% (0.30) | +1.5% (0.32) | +0.5% (0.13) | +1.3% (0.25) |
| From 2009-01-02 | +0.8% (0.21) | +0.9% (0.21) | +0.1% (0.04) | +0.5% (0.14) |
| From 2011-08-01 | +0.7% (0.19) | +0.7% (0.18) | +0.4% (0.14) | +0.5% (0.15) |

- **Real value was no better than nominal value.** On the same days it was weaker in each span. The two ranks are alike but not the same: over 72 quarter starts from 2008 to 2026, their mean rank correlation is 0.71. The difference holds two things, relative prices and the basket of the effective rate. This test can't say which of them cost the return, so it does not reject the source's bilateral measure.
- **The new years added almost nothing.** From October 2004 to October 2008, the parent had no book. This unit's mean excess there was +0.1% a year.
- **One quarter still matters.** The last quarter of 2008 earned 7 of the run's 22 points over bills, against 12 of 28 in the parent. The book held five currencies then, with half of the capital short the Canadian dollar. So the wider book shrank that quarter's share, but did not end it.
- **The first quarter was thin again.** From October to December 2004, only the franc, the Canadian dollar and the yen had a year of prices. From January 2005 six currencies did, and the Australian dollar joined in 2007.
- **Momentum earned nothing for the third time.** Alone, its mean excess is −0.2% a year (−0.05) over the full run. Carry alone earned +1.0% a year (0.20).

The three trials now say much the same thing. Quarterly sorts of these currencies earn near 0.7% a year over bills after 2011, and that is too little to tell from luck.

## What it did without

- **The bilateral real rate of the source.** FRED's consumer price series for six of the countries stopped between 2021 and 2025, so the rule uses the effective rate.
- **Three of the ten currencies.** SEK, NOK and DKK are not registered in dollars. They are recorded under `wanted`.
- **The fundamentals of Menkhoff and others (2017).** Productivity, export quality, net foreign assets and output gaps are not registered for these countries.
- **Real-time BIS values before 2014.** FRED's first vintage is from 2014-02-18, so earlier values use the harness's estimated release dates and that vintage's values.

## Literature issues opened

- Menkhoff, Sarno, Schmeling and Schrimpf (2017), Currency value (#5082).
