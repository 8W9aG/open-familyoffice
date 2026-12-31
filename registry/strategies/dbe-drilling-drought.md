# Energy after a long shortage of drilling

Draw `draw-1231204328`: an explore draw for a quarterly strategy in the commodities market. This thesis was written before any test.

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
