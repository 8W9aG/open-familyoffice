# Commodity futures through the bill yield's tightening cycle

Draw `draw-1212215502`: a revise draw for a quarterly strategy in the futures market, on `commodity-futures-rising-bill-yield`, which was rejected. This is the third trial in the family of `commodity-futures-restrictive-policy`. This thesis was written before any test.

## What failed in the earlier unit

`commodity-futures-rising-bill-yield` held eight commodity futures while the three-month bill yield was more than 0.125 points above its value a quarter earlier. Its Sharpe ratio was −0.13, against +0.30 for the futures bought and held and +0.27 for the first unit. Its write-up found two causes, after the test:

- **A pause looked like the end of a tightening.** A change over one quarter is near zero while the Fed waits between increases. So the rule held bills from the fourth quarter of 2006 to the third of 2007, when the first unit held the futures and the basket rose in each quarter.
- **A rebound after a crash looked like a tightening.** In the second quarter of 2008 the bill yield rose about 0.3 points after a fall of almost two points. The rule held the futures in the third quarter of 2008, which lost 25.9%.

Both causes come from the rule's short memory. It compares the yield only with one value a quarter ago. So it can't tell where the yield is in its cycle.

## The claim

Commodity futures earn more than bills from the start of a tightening cycle to the first cut, pauses included. A tightening cycle can be read from where the bill yield stands in its own recent range: well above its low of the past two years (a cycle started), and not far below its high of the past year (no cut yet). At the start of each quarter, hold the eight CME Group commodity futures in equal shares while both hold, and bills otherwise. This should give a higher net Sharpe ratio than the futures bought and held and than both earlier units.

## The mechanism

- The premium is the family's. The Fed tightens when demand for raw materials is high, inventories are low and inflation rises. Then the futures curve tends to backwardation, and producers who hedge pay a premium to the holder of the futures. When the Fed eases, demand has fallen, and the futures lose.
- A pause is not an easing. While the Fed waits at a high rate, the conditions that made it tighten are still there. A rule that reads the level of the yield against its range keeps the futures through a pause. A rule that reads only its last change does not.
- A first cut moves the bill yield down by about a policy step, and the market prices it before the Fed acts. So a fall from the one-year high by more than a step shows that the easing has started.
- A rebound from a crash starts far below the one-year high. So the second condition keeps the rule in bills after a crash, such as in 2008, until the yield is back near its high.
- Who loses: producers who sell futures to hedge when inventories are low, and investors who hold a commodity index through the easing cycles.

There are reasons to expect less:

- The bill yield also moves on bill supply, debt-ceiling dates and flights to quality.
- The rule is in the futures for a long time after the last increase. A long pause can end in a fall of the futures before the first cut, if demand turns before the Fed does.
- From 2009 to 2015 and from 2020 to 2021 the yield was near zero, so the rule holds bills then. That is right only if the claim is right.

## Hindsight

This rule comes from the second unit's result on the same years. The quarters in 2006, 2007 and 2008 that motivate it were known when it was written. So a better result in those quarters is weak evidence. The family's three trials count in the deflated Sharpe ratio. The parameters are set below from the size of a policy step and the length of a cycle, and no other values will be tried in this unit.

## The sources

- Jensen, G. R., Johnson, R. R. and Mercer, J. M. (2000). Efficient use of commodity futures in diversified portfolios. *Journal of Futures Markets* 20(5), 489–506. Its sample is 1973 to 1997, and it was published in 2000, as the second unit's write-up gives from the abstract. It splits the sample by the direction of the last change in monetary policy, which holds through a pause: a month is restrictive from the last increase until the next cut. This rule's two conditions are a stand-in for that direction, from the bill yield, because the discount rate and the target range are not registered. The review is open as #1957.
- Conover, Jensen, Johnson and Mercer (2010), as cited in the second unit's write-up, #2262. It states no sample end, so none is given.
- That the bill yield reads the cycle is this thesis's own argument. No source read here tests it.

## What the dependency graph says

The thesis uses no edge from the graph. Of the eight futures, only `ZC` has a research report (`docs/tickers/ZC.md`, `data_through: 2026-12-11`). Its section 4 says that the latest build has no usable edge for `ZC`. The other seven have no report, so no edge from `fred/DTB3` to them is read here.

## The exact rule

- Tickers: `CL`, `ZC`, `ZW`, `ZS`, `LE`, `GC`, `SI`, `HG`, Yahoo Finance's continuous front months, as in the earlier units.
- Dataset: `fred` / `DTB3`, read as known at each bar.
- Horizon: `quarterly`.
- Parameters:
  - `cycle: 504` daily values (about two years, the span of a usual tightening cycle) for the low.
  - `year: 252` daily values for the high.
  - `rise: 0.25` percentage points (one usual policy step) above the low.
  - `fall: 0.25` percentage points (one usual policy step) below the high.
- Condition: `difference(series(fred.DTB3), min(series(fred.DTB3), cycle)) > $rise and difference(max(series(fred.DTB3), year), series(fred.DTB3)) < $fall`.
- Sizing: `weights: equal`, `side: long`. One eighth in each future when the condition holds, else bills.
- Benchmark: the default, 1/N of the eight futures bought and held.
- `family: commodity-futures-restrictive-policy`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the futures' and above both earlier units' on the same run, with a maximum drawdown far below the futures'. The sample has about 105 quarters and four tightening cycles, so the deflated Sharpe ratio may stay below 0.95 even if the claim is true.

Refuted if the net Sharpe ratio is not above both the benchmark's and the first unit's, or if the basket's mean quarterly return in the quarters that the rule holds it is not above its mean in the other quarters.
