# Energy and base metals while banks ease their lending standards

Draw `draw-1224041318`: an explore draw for a quarterly strategy in the commodities market. This thesis was written before any test.

## The claim

At the start of each quarter, hold energy and base metals when the net share of US banks that tighten their standards on business loans is lower than in the survey before. Hold bills otherwise. The claim is that these commodities earn more per unit of risk in the quarters after credit gets easier than they earn on average.

No commodity unit in the registry reads bank credit. `commodity-etfs-financial-conditions` reads an index of market conditions each week. `cyclical-commodities-two-year-rising`, `commodity-futures-restrictive-policy` and `commodities-industrial-production` read rates and output. This rule reads banks' own answers on whether they will lend.

## The mechanism

The Federal Reserve's Senior Loan Officer Opinion Survey asks banks each quarter whether they tightened or eased their standards for business loans. Lown and Morgan (2006) find that shocks to these standards go with changes in business loans and in real output. Firms use loans to build plant, buy equipment and carry stocks of raw materials. So a squeeze in credit cuts the demand for fuel and metals over the next quarters, and firms also run down the stocks that they hold. When the squeeze lets up, both reverse.

The supply of energy and metals is slow to change, so a change in demand moves the price. The losers are holders of commodity funds who hold through a credit squeeze, and those who come back only when output has already recovered. The survey is public and slow, so the claim needs these holders to underweight it.

Farm products are left out, because people buy food in a recession too. Gold and silver are left out, because investors buy them in a crisis.

The rule reads the change in net tightening, not its level. The level is still high just after a crisis, when commodities are cheap. This is the reason that `hyg-lending-standards` gives.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. The project has read only its abstract (`hyg-lending-standards`), and #1628 asks for a review. It is about loans and output, not commodity prices. The step to commodities is this thesis's own, so the spec sets no `source`.
- Gorton and Rouwenhorst (2006), [reviewed here](../../docs/literature/commodity-futures-facts.md), for the premium that the rule tries to time. The review reports 5.23% a year from 1959 to 2004, and 3.67% a year with a t-statistic of 0.76 from 2005 to 2014.
- The report on [`DRTSCILM`](../../docs/tickers/DRTSCILM.md), with data through 2026-10-01.

**This is not a blind test.** The same gate was a paper trade on high-yield bonds before its family grew, and most of that edge came from 2007 to 2009. The report on the survey says when its peaks came: 2008, 2020 and 2023. It is also known that commodities crashed in 2008 and 2020. The deflated Sharpe ratio counts one trial for this new rule, so it understates that search.

## The dependency graph

The report on `DRTSCILM` says that the latest build has no usable edge for the survey. `DBE` and `DBB` have no report. The draw suggested edges from euro-area consumer prices to `DBE`, and from the Danish interbank rate and `EZA` to `DBB`. Other units already test those three, and this rule uses none of them. So the graph gives this thesis no support.

## The exact rule

- **Tickers:** `DBE` (Invesco DB Energy Fund) and `DBB` (Invesco DB Base Metals Fund).
- **Rebalance:** quarterly, on daily bars.
- **Signal:** `series(fred.DRTSCILM) < lag(series(fred.DRTSCILM), surveys)`, with `surveys: 1`.
- **Position:** half the book in each fund when the signal holds, else three-month bills.
- **Timing:** the survey comes out about a month into each quarter. So at the start of a quarter, the newest survey is about two months old.
- **Benchmark:** the two funds held in equal parts.

The one-survey change is the one that the bond and crypto units use. It is not tuned, and there is one trial.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above that of the two funds held, from 2007 to 2026, with a smaller drawdown. The rule should be out in late 2008 and in the second quarter of 2020.

Any one of these refutes it:

- The net Sharpe ratio is not above the benchmark's.
- The mean excess over the benchmark after costs and tax is not above zero.
- The benchmark's mean return in the quarters that the rule holds is no higher than in the quarters that it doesn't.

If the first two pass only because of 2007 to 2009, the thesis has the support of one crisis, not of a cycle that repeats.
