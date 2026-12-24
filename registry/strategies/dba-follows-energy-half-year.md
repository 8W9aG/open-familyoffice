# Agriculture after energy rises, monthly

Draw `draw-1224011839`: an explore draw for a monthly strategy in the commodities market. `DBA` and `DBE` are two of the draw's suggested tickers. No strategy in the registry holds `DBA` alone. This thesis was written before any test.

## The claim

When energy futures rose over the last half year, agricultural futures earn more in the next month than they do at other times. So a rule that holds `DBA` (Invesco DB Agriculture Fund) only after such a rise earns a higher Sharpe ratio than `DBA` held all the time.

## The mechanism

Energy reaches the price of crops by two paths, and both are slow.

- **Cost.** Diesel, drying fuel and nitrogen fertiliser, which is made from natural gas, are part of the cost of a crop. A grower who pays more plants less or fertilises less, and that shows in supply only at the next harvest.
- **Demand.** Ethanol takes a large share of the US corn crop, and sugar cane goes to ethanol in Brazil. Dearer motor fuel raises what a distiller can pay. Corn, soybeans and wheat compete for the same land, so the pull on corn reaches the others at the next planting.

The rule earns money only if the futures market is slow to price these paths. The traders who lose are those who price a crop from its own weather and stock reports, and add the energy price late.

There are strong arguments against it. Energy prices are public each second, so the futures may already hold their effect. A half-year rise in energy also comes with a weak dollar and strong growth, which move all commodities together, so the rule can be a trend rule under another name. Trend rules on commodity ETFs were rejected here many times.

## The sources

This unattended run read no outside source (#1528), and `docs/literature/` has no page on the pass-through of energy prices to crops. So the thesis rests on the mechanism only, and the spec sets no `source`. The whole backtest is one sample. The statements on costs and ethanol above are general knowledge, not checked against a source in this run.

One earlier result bears on it. `cotton-follows-crude-quarter` (rejected) held cotton futures after spot crude rose over 63 values, and its timing was no better than chance. That unit rests on the substitution of cotton for polyester. This one rests on the cost of crops and on ethanol, reads the whole energy fund and holds the whole agriculture fund over a longer window. So it is a new idea, not a revision, but that result lowers what to expect.

## What the dependency graph says

The latest build has no usable edge into `DBA` (`scripts/ticker_profile.py DBA`, run on 2026-12-23), and the suggested edges from the build as of 2020-01-01 have none either. `DBA` has no ticker report. So the graph gives this thesis no support, and it uses no edge. The profile was read before the thesis: it shows that `DBA` returned about 1.1% a year from 2007, with a largest loss of 68%. It says nothing on energy.

## The exact rule

- Ticker: `DBA` (traded). `DBE` (Invesco DB Energy Fund) is read only (`reads`). Both are Yahoo Finance daily bars.
- Horizon: monthly. The rule decides at the start of each month.
- Gate: hold `DBA` with the whole book while the return of `DBE` over its last `window: 126` bars, about half a year, is above `zero: 0`. Else hold three-month Treasury bills.
- `DBE` holds futures and rolls them, so its return has no roll jumps, as a front-month series would.
- Benchmark: `DBA` bought and held.
- No parameter is tuned. Half a year is about the time from planting to harvest of a US summer crop.

## The result expected, and what refutes it

Expected: a Sharpe ratio above `DBA`'s, with a smaller largest loss, because the rule is in bills through the energy falls of 2008, 2014 to 2015 and 2020.

Refuted if the net Sharpe ratio is not above `DBA`'s, or if the largest loss is not smaller, or if the timing is no better than a random exposure of the same size (an exposure-null p-value above 0.10).
