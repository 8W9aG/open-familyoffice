# Agriculture after energy rises, monthly

Draw `draw-1224011839`: an explore draw for a monthly strategy in the commodities market. `DBA` and `DBE` are two of the draw's suggested tickers. No strategy in the registry holds `DBA` alone. This thesis was written before any test.

## In brief

- **Claim:** agricultural futures earn more in the month after energy futures rose over half a year.
- **Rule:** Each month, hold DBA while DBE's return over its last 126 daily bars is above zero, else bills.
- **Result:** Sharpe −0.10 against DBA's +0.04 from 2007 to 2026, with a drawdown of 65% against 68%; rejected.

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

## The test

`uv run python scripts/backtest.py dba-follows-energy-half-year` ran the spec once, from 2007-08-02 to 2026-12-23 (4,880 daily periods), with costs, UK tax and idle cash at the three-month bill rate. It is the first trial of its family.

## The result

| | The rule, net | DBA bought and held |
| --- | ---: | ---: |
| Total | −7.0% | +16.1% |
| Return a year | −0.4% | +0.8% |
| Volatility a year | 12.0% | 16.4% |
| Sharpe ratio | −0.10 | +0.04 |
| Largest drawdown | 65.0% | 68.2% |

- **Verdict label: rejected.** The deflated Sharpe ratio is 0.332 against the level 0.95, over 1 trial. StepM does not reject a zero alpha. The largest drawdown is over the cap of 50%.
- **The timing is no better than chance.** The rule held `DBA` 55% of the time, in 22 spells. It is at the 23rd percentile of random exposures of the same size (p = 0.77).
- **Costs.** They took 9.5% of capital, and 61% of the Sharpe ratio before costs. `DBA` has no quoted spread in the registry, so the harness estimates one from daily ranges, which may be too high. The timing fails with or without that cost.

**Did the thesis hold?** No. Two of its three tests refute it: the Sharpe ratio is below `DBA`'s, and the exposure null's p-value is above 0.10. The largest loss is smaller by only 3.2 points, although the rule was in bills for 45% of the time.

## Where it failed

I split the days by the rule's state after I saw the result. This is hindsight, not a test.

| State | Days | `DBA`, mean a year | Standard error |
| --- | ---: | ---: | ---: |
| Energy up over half a year, held | 2,669 | +0.3% | 5.0% |
| Energy down over half a year, in bills | 2,211 | +4.3% | 5.6% |

- **The sign is the wrong way round, but the gap is noise.** `DBA` did better after energy fell, by less than one standard error of the difference.
- **It avoided some falls.** The rule was in bills for all of 2015, when `DBA` lost 17.2%.
- **It missed the crops' own rallies.** `DBA` made 22.4% in 2010 and 32.7% in 2024, and the rule made −3.0% and +7.6%. It was in the market for only 18% of 2024.
- **It was in at the start of the 2008 fall.** Energy was still up on the half year until the autumn, so the rule held `DBA` until 2008-10-01.

So this test shows no slow path from energy to crops that a holder of `DBA` can earn. Either the futures price the energy costs at once, or the effect is too small to see beside the crops' own news. With `cotton-follows-crude-quarter`, this is the second rule here that buys crops after energy rose and finds nothing.

## What it had to do without

- **The cost itself.** The rule reads a fund of oil products and natural gas as a proxy for fuel and fertiliser. No registered dataset gives the price of fertiliser or ethanol (`wanted`).
- **Distributions in the signal.** `ticker(DBE)` reads the price without distributions. `DBE` paid some, so its half-year return is read a little too low after each ex-date.
- **A pure crop fund.** `DBA` also holds cattle, hogs and softs, which the ethanol path hardly reaches.
- **A long sample.** Both funds start in 2007, so the sample holds only a few large energy cycles.

## Literature issues opened

None. The thesis cites no source, and this unattended run read none.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 4 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -0.37% | -0.29% |
| Sharpe ratio, net | -0.098 | -0.092 |
| Maximum drawdown | -65.0% | -65.0% |
| Costs, of capital | 9.5% | 8.1% |
| Deflated Sharpe ratio | 0.332 | 0.343 |

The verdict does not change.
