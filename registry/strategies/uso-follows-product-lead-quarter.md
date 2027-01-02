# Crude oil after heating oil outruns it

Draw `draw-1225213454`: an explore draw for a daily strategy in commodities. `USO` is one of the tickers that the draw suggests. This thesis was written before any test.

## The claim

`USO` earns more while heating oil futures (`HO`) have risen more than crude futures (`CL`) over the past quarter than while they have risen less. A rule that holds `USO` only in the first state, and three-month Treasury bills in the second, beats `USO` bought and held after costs.

## The mechanism

No one burns crude oil. The demand for it comes from the demand for fuels. When fuel is scarce, its price rises first, and the refining margin widens. A wide margin makes refiners run more crude, so they bid for more barrels over the weeks that follow. When the margin narrows, refiners cut their runs, and crude loses its buyer. In the energy trade this is known as the Verleger hypothesis: product prices lead the price of crude.

Refiners can't respond at once. They buy crude weeks before they run it, and their maintenance is planned ahead. So the effect on crude can last for weeks. The side that loses is the producer or fund that sells crude on last month's glut of crude, while fuel is already short.

The counter-argument is strong. `HO` and `CL` trade in the same hours on the same exchange, and every oil trader sees the margin. So the price of crude may hold the news already. Also, the margin widens when crude falls on its own, such as from new supply, and that isn't a sign of demand.

## The sources

- **Baumeister, Kilian and Zhou,** "Are Product Spreads Useful for Forecasting Oil Prices? An Empirical Evaluation of the Verleger Hypothesis". This is an unattended run, so the paper was not read. It is named from general knowledge as the study of this hypothesis. The rule here isn't the paper's, so the spec gives no `source` and no dates, and the whole sample is one test.
- **The research reports on `HO` and `CL`** (`docs/tickers/HO.md`, `docs/tickers/CL.md`) name the refining margin as a driver of both prices. Neither proposes this rule.

## What was tried before

- `crack-spread-fade-ho-cl-daily` traded the margin itself, betting that it falls back. It was rejected, with a loss before costs too. So a wide margin tends to last, which this thesis needs.
- `xom-refining-crack-margin-regime` read the 63-day gap between heating oil and crude to hold `XOM`, and was rejected.
- `crude-roll-yield-filter` and `crude-stocks-yoy-uso-weekly` held `USO` on signs of low crude stocks, and were rejected. This rule reads the scarcity of fuel, not of crude.

This rule trades another asset than the first two units and reads another signal than the last two, so it is a family of its own.

## What the dependency graph says

The reports on `HO` and `CL` say that the latest build has no usable edge into either. `USO` has no report, and the graph's committed file names no edge for it. The thesis uses no edge, and the graph gives it no support.

## The exact rule

- **Held:** `USO` only. `HO` and `CL` are read and never held.
- **Signal:** `return(ticker(HO), 63) > return(ticker(CL), 63)`, on `USO`'s daily bars. The harness adjusts both futures at each roll, so the gap holds no roll jump.
- **Position:** the whole book in `USO` while the signal is true, else three-month Treasury bills.
- **Rebalance:** daily.
- **Window:** 63 bars, about a quarter, as in `xom-refining-crack-margin-regime`. It isn't tuned, and no other window will be tried in this unit.
- **Benchmark:** `USO` bought and held.

## The result expected, and what refutes it

- **Expected:** a net Sharpe ratio above that of `USO`, and a mean return on the days held above the mean of random days with the same exposure.
- **Refuted** if the net Sharpe ratio isn't above `USO`'s, or if the exposure null gives a p-value above 0.05. The second test matters more: `USO` lost most of its value, so any rule that is often in bills beats it.
