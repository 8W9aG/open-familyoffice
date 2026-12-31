# Energy after a long shortage of drilling

Draw `draw-1231204328`: an explore draw for a quarterly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** Energy futures earn more per unit of risk after a long shortage of oil and gas drilling.
- **Rule:** Each quarter, hold DBE while US drilling over the last year is below its five-year mean, else bills.
- **Result:** Sharpe +0.43 against DBE's +0.14 from 2007 to 2026, with a drawdown of 60% against 87%; candidate.

## The claim

At the start of each quarter, hold a fund of energy futures (`DBE`) when US oil and gas drilling over the last year was below its average of the last five years. Hold three-month Treasury bills otherwise. The claim is that energy earns more per unit of risk after a long shortage of drilling than it earns on average.

## The mechanism

A well's output falls each year after it is drilled. So producers must keep drilling only to keep output level. When they drill less than usual for a year or more, future supply shrinks. New supply takes months for a shale well and years for an offshore field. Until it comes, demand meets less oil and gas, and the price rises. When producers drill more than usual, the reverse happens.

The buyer of energy futures earns this only if the market underweights it. Two groups can lose to the rule. Producers cut budgets after a fall in the price and sell their output forward to protect their debts. Investors leave energy funds after losses, when the news is about today's full tanks and not about the wells that nobody is drilling.

**The case against it.** The drilling index is public, and futures prices can already hold the news. Producers also cut drilling *because* the price fell. So the rule often buys after a fall, against the trend, and it can buy years too early.

## What is new here

No unit in the registry reads drilling. `commodity-value` and `perennial-softs-five-year-value` buy what is cheap against its price of five years ago. `commodities-industrial-production` reads total output, as a measure of demand. `mu-capex-discipline-timing` reads one memory maker's investment to time its own stock. The crude stock rules, such as `crude-stocks-yoy-uso-weekly`, read today's supply. This rule reads investment in future supply.

## The sources

- Anderson, S. T., Kellogg, R. and Salant, S. W. (2018). Hotelling under pressure. *Journal of Political Economy* 126(3), 984–1026. It argues that the output of existing wells does not respond to the price, and that drilling does. The project has not read it: this run may not read the web, so this line is from memory. It is about output, not about returns.
- Titman, Wei and Xie (2004), [reviewed here](../../docs/literature/capital-investments-stock-returns.md) from its abstract. Companies that raise investment a lot earn less afterwards. It is about stocks.
- Cuddington and Jerrett (2008), [reviewed here](../../docs/literature/super-cycles-real-metals-prices.md), for cycles in real commodity prices that last for decades. It is about metals.

None of them tests drilling as a signal for the returns of energy futures. That step is this thesis's own, so the spec sets no `source`.

**This is not a blind test.** It is well known that oil fell in 2008, 2014 to 2016 and 2020, and that it rose in 2021 and 2022. It is also well known that drilling fell after each fall. I chose the rule from the mechanism, and I looked at neither the drilling index's values nor its relation to `DBE` first.

## The dependency graph

The drilling index is not in the graph, and the draw suggested no edge. `DBE` has no report. So the graph gives no support to this thesis, and the rule rests on no edge.

## The exact rule

- **Ticker:** `DBE` (Invesco DB Energy Fund), which holds futures on crude oil, Brent, gasoline, heating oil and natural gas.
- **Signal:** FRED's `IPN213111S`, the Federal Reserve's index of industrial production for drilling oil and gas wells, monthly and seasonally adjusted, as known then. The rule is on when the mean of its last 12 months is below the mean of its last 60 months.
- **Rebalance:** at the start of each quarter, on daily bars.
- **Position:** the full book in `DBE` when the signal is on, else three-month Treasury bills.
- **Benchmark:** `DBE` bought and held.
- **Parameters:** `year: 12` and `cycle: 60`. A year removes short stops, and five years is the length that the project's value rules use. There is one trial, with no search.

ALFRED keeps vintages of the index only from February 2015. So before then the rule reads the values of the first vintage, at an estimated release date. Those values hold revisions that nobody had then.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above that of `DBE` held, with the rule in the fund for about half of the quarters.

Any one of these refutes it:

- The net Sharpe ratio is not above the benchmark's.
- The mean excess over the benchmark, after costs and tax, is not above zero.
- `DBE`'s mean return in the quarters that the rule holds is no higher than in the quarters that it does not.

The signal is slow, so there can be only three or four separate spells since 2007. Even a good result is then weak evidence.

## The test

`uv run python scripts/backtest.py dbe-drilling-drought`, on daily bars from 2007-04-03 to 2026-12-30 (4,968 periods). It is one trial of a new family. A second run, after an edit to the words of `wanted`, read the same data. Results are after costs and before UK tax, and idle cash earns the three-month bill rate.

## The result

**Verdict: `candidate`.** The rule beat the fund, but the check on that gap did not pass, and its drawdown is over the cap.

| | The rule, net | `DBE` held |
| --- | --- | --- |
| Return a year | +8.5% | +1.5% |
| Volatility | 20.0% | 28.5% |
| Sharpe ratio | +0.43 | +0.14 |
| Maximum drawdown | −60.3% | −86.8% |

- **Passed:** the look-ahead oracle, the deflated Sharpe ratio (0.972 against the level of 0.95, over one trial) and StepM.
- **Failed:** the excess after costs and tax. The rule's monthly Sharpe ratio is 0.059 above the fund's, with a one-sided p of 0.19 against the level of 0.10.
- **Failed:** the maximum drawdown, 60.3% against the cap of 50%.
- **Exposure:** the rule held the fund 48% of the time, in five spells. A random book with the same time in the market does as well 2.2% of the time (p = 0.022). That test takes the days as many separate draws. Five spells are far fewer, so the p overstates the evidence.
- **Against gold:** its mean return was a little below that of `GLD`.

The figures below are my own computations from the record's series, not harness checks. Their Sharpe ratios are over bills.

**The five spells that the rule held:**

| Spell | Return a year | Sharpe ratio | Total |
| --- | --- | --- | --- |
| July 2009 to October 2011 | +2.0% | +0.20 | +4.6% |
| July 2015 to April 2019 | −3.0% | −0.03 | −10.7% |
| July 2020 to July 2022 | +66.6% | +1.80 | +177.8% |
| April 2023 to July 2023 | −24.0% | −1.08 | −6.8% |
| October 2025 to December 2026 | +54.5% | +1.21 | +71.8% |

**The fund's return by quarter:**

| Quarters | Count | Mean | Median | Up |
| --- | --- | --- | --- | --- |
| Signal on (held) | 38 | +5.3% | +4.7% | 22 |
| Signal off (bills) | 41 | −1.1% | +2.1% | 24 |

The means differ by 6.3 points, with a t-statistic of 1.6. The fund rose about as often in both sets. The gap comes from the size of a few moves.

**Two spells carry the result.** I took out the spells from July 2020 and from October 2025 after I saw the result, so this split describes the result and tests nothing. Without them, the rule's Sharpe ratio is +0.01 and the fund's is −0.20. The rule then returned 0.4% a year, less than bills. In the last spell, one quarter gave most of the gain: the fund rose 69% in the first quarter of 2026. To the end of 2025, the rule's Sharpe ratio is +0.32 against +0.03.

**The rule bought too early, as the thesis feared.** Its drawdown ran from April 2011 to January 2016. It bought at the start of July 2015, and the fund fell 21% in that quarter. The rule then held to April 2019, through the fall of 30% in the last quarter of 2018, and lost money over almost four years of low drilling. That is the clearest case in the sample of what the thesis describes, and the thesis failed in it.

**What it missed was partly luck.** The rule was out in the second half of 2008 and in the first quarter of 2020, when the fund lost 27%, 48% and 44%. It was out because drilling was above its five-year mean. High drilling did not cause the bank failures or the pandemic. But a market with ample supply can fall further when demand stops, and that fits the mechanism.

**Did the thesis hold?** None of the three results that would refute it came about. The Sharpe ratio is above the fund's, the mean excess is above zero (+0.013% a day), and the fund did better in the quarters that the rule held. But the support is weak. Two of five spells made almost all of the gain over bills. The large gains of 2022 and 2026 came in single quarters, so a shock to supply can explain them as well as a shortage of wells can. I did not test which.

## What it had to do without

- **Vintages before 2015.** The first entry and the first exit, in 2009 and 2011, use values that were revised later, at estimated release dates.
- **A long sample.** `DBE` starts in 2007 and the index in 1972. So the test misses the drilling busts of the 1980s and 1990s.
- **Drilling outside the US.** The index counts US wells only, and `DBE` holds futures whose prices are set by world supply.

## Datasets that would make it better

The YAML lists two under `wanted`: the Baker Hughes rig count, and back-adjusted energy futures from the 1980s. This run could not read the web, so what each one holds is from memory.

## Literature

Issue #5135 asks for a review of Anderson, Kellogg and Salant (2018). The project has reviewed the other two sources.
