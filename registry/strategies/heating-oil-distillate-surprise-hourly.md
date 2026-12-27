# Heating oil against crude after a distillate report that differs from its season, hourly

Draw `draw-1227211609`: an explore draw (`strategies`, `futures`, `hourly`). The draw suggested the tickers `6E`, `MGC`, `HE`, `HO` and `CT`. This unit uses `HO` from that list, against `CL`. This thesis is committed before any test.

## In brief

- **Claim:** Heating oil beats crude in the week after US distillate stocks fall by more than usual for the season, and lags it after the reverse.
- **Rule:** After each weekly EIA report, hold HO long and CL short if stocks fell more than the five-year mean for the week, else the reverse.
- **Result:** Return +4.5% a year against bills' +4.2% from 2024 to 2026, Sharpe +0.13, with a drawdown of 25%; rejected.

## The claim

Each week the EIA reports US distillate stocks. When they fall by more than usual for that week of the year, heating oil futures (`HO`) earn more than crude futures (`CL`) until the next report. When they fall by less than usual, or rise by more, `HO` earns less than `CL`. So a pair that takes its side from each report, and keeps it for the week, earns more than bills after costs.

## The mechanism

Distillate is diesel and heating oil. Low stocks leave less to absorb a shock, so holders of the fuel value it more, and the refining margin over crude rises. Stocks have a strong season, so a fall in winter alone is no news. The part of a change that differs from the same week of past years is closer to news. The claim needs that part to reach the price slowly, because the rule fills about an hour after the report. Stocks also rebuild slowly, so one week's shortage can last for more weeks, and the premium for it with them.

Who loses: refiners who sell fuel forward, and pay to pass on the price risk in a short market. So do traders who read the headline change and not its season.

The mechanism is weak at one point. The report is public to everyone at 10:30 New York time, and the first move takes minutes. A seasonal mean is also a crude forecast. Analysts publish better ones, which this repo does not have, so part of this "surprise" was expected.

## The sources

- Gorton, Hayashi and Rouwenhorst (2013), `docs/literature/commodity-futures-fundamentals.md`: low inventories go with higher later futures returns. The repo's page read the abstract, not the journal paper. The paper is about the level of stocks over months, not one week's change.
- `docs/tickers/HO.md` (`data_through: 2026-12-07`): its second idea holds `HO` long and `CL` short while distillate stocks are low. The pair and the series come from there, so this unit carries that report's hindsight. The spec sets `sample_end: 2026-12-07`. Almost no data is after it.
- Units of this registry that I read first. All were rejected, so the prior is poor:
  - `distillate-stocks-low-ho-cl-weekly` tested the report's idea, on the level of stocks, each week. Sharpe ratio −0.30.
  - `crude-draw-uso-weekly` held `USO` after a fall in crude stocks. Sharpe ratio −0.36.
  - `crude-stocks-change-uso-session` and `crude-eia-report-drift-hourly` traded crude for some hours after each report. Costs took most of the loss.

This unit differs in three ways. It reads the change less its season, not the level or the raw change. It holds the refined fuel against crude, so the oil price itself mostly cancels. It acts in the hour after the report and trades at most once a week, so costs are lower than for a trade each report day. It is a new family, because no earlier unit has this signal.

No new source was read. This run is unattended, so it read no external page.

## What the dependency graph says

Section 4 of `docs/tickers/HO.md` says that the latest build has no usable edge for `HO`. `registry/graphs/suggested-edges.json` has none for `HO`, `CL` or the distillate series. The rule uses no edge.

## The exact rule

- **Tickers:** `HO` and `CL`, Yahoo's front-month futures, which the harness back-adjusts at each roll.
- **Signal:** g is the percentage change in distillate stocks from one report to the next (`macro-calendar` `wpsr.distillate`, field `stocks`). Take g at 52, 104, 156, 208 and 260 reports back, and subtract the latest g from each. The surprise is the sum of these five differences. It is above 0 when stocks fell by more than the five-year mean for the week.
- **Position:** when the surprise is above 0, half of the book long `HO` and half short `CL`. When it is below 0, the reverse. The side can change only after a report, usually Wednesday at 10:30 New York time, and the pair is always held.
- **One expression** gives the legs opposite signs. On `HO` it reads 1 − `HO`/`CL`, and on `CL` it reads `HO`/`CL` − 1. `HO` is in dollars a gallon and `CL` in dollars a barrel, so `HO`/`CL` is about 0.04, and the signs never change. Divided by the surprise, only the sign counts.
- **Buffer:** 0.10 of a held weight, so that drift alone doesn't trade each hour.
- **Parameters:** `change: 1`, `year1` to `year5` = 52, 104, 156, 208, 260 reports, `buffer: 0.10`. The five years are the EIA's own comparison. None was tuned.
- **Benchmark:** bills (`DTB3`), because the pair holds no net exposure.
- **Costs:** the harness's, with each future's spread estimated from hourly ranges (#1175).

## The result expected, and what refutes it

- **Expected:** about 100 reports and 40 to 50 changes of side in two years, a mean return a little above 0 before costs, and a net Sharpe ratio near 0.
- **Refuted** if the net Sharpe ratio is not above 0, or if the pair's mean return before costs is not above 0.
- Yahoo keeps about 730 days of hourly bars, too few to pass the deflated Sharpe ratio (#1360). So a pass of the other checks would be a reason to get longer data, not a result.

## The test

`uv run python scripts/backtest.py heating-oil-distillate-surprise-hourly`, on Yahoo's hourly bars of `HO=F` and `CL=F`, with the harness's range-estimated spreads and IBKR's fees. The record covers 13,958 periods, from 2024-07-19 to 2026-12-24. There was one run, so the ledger has one trial. After the claim, I removed an unused parameter, `one: 1`, from the thesis's list. The rule did not change.

## The result

**Rejected.** From `backtests/heating-oil-distillate-surprise-hourly.json`: a return of +4.5% a year against bills' +4.2%, a Sharpe ratio of +0.13 and a drawdown of 24.9%. The deflated Sharpe ratio is 0.582 against the level of 0.95. StepM doesn't reject zero. The monthly Sharpe gap over bills has a one-sided p of 0.44. The returns are net of costs and before tax, because the tax rules here don't cover short positions.

**The thesis was not refuted, and it was not shown.** It named two results that would refute it: a net Sharpe ratio not above 0, or a mean return before costs not above 0. Neither came. But the net result can't be told from bills, and costs took 23.8% of capital in 2.4 years.

**Before costs, the sign is right but the evidence is weak.** I computed this outside the harness, from the same adjusted bars, with the fill at the close of the first bar that starts at or after the report. There were 127 reports and 59 changes of side.

| Reports | Count | Mean a report, before costs | t |
| --- | ---: | ---: | ---: |
| All | 127 | +21.8 bp | +1.52 |
| `HO` long, `CL` short | 59 | +30.4 bp | +1.68 |
| `HO` short, `CL` long | 68 | +14.4 bp | +0.66 |
| Surprise above its median size | 63 | +38.9 bp | +1.80 |
| Surprise at or below it | 64 | +4.9 bp | +0.26 |
| The first six shared bars after the fill | 127 | −6.9 bp | −1.50 |
| The rest of the week | 127 | +28.7 bp | +2.03 |

- **A few weeks matter.** Without the best three, the mean is +10.9 bp, with t +0.83. The largest, from 2026-03-04, gave +5.4%.
- **One year made the profit.** Over bills and after costs, the record's returns sum to −6.0% in 2024, +14.6% in 2025 and −2.5% in 2026.
- **The splits are not tests.** I looked at each after the result. That the gain comes late in the week, and after large surprises, may be chance.

**After the source's date:** the split is at `docs/tickers/HO.md`'s `data_through`, 2026-12-07. The 288 periods after it have a Sharpe ratio of −1.51. They hold three reports, so they say almost nothing.

## A longer look, on daily bars

Two years are too few, so I also read the same signal on daily bars from 2003, outside the harness. The fill is the close of the session after the report's. This check was not in the thesis, and it is not in the ledger. No parameter was changed.

Over 1,220 reports, the pair earned +9.7 bp a report before costs, with t +1.95, or about 5.0% a year. The Sharpe ratio before costs is 0.40. The mean was +4.0 bp (t +0.62) to March 2015 and +15.4 bp (t +2.02) after it. Without the best three weeks of 1,220, the mean is +6.4 bp, with t +1.38.

The rule changed side about 22 times a year. At this record's cost, about 18 bp for each unit of turnover, that is about 8% a year. So the gain before costs would not pay for the trades, unless the true spread is much below the estimate.

## What it had to do without

- **A quoted spread.** The spread is estimated from hourly ranges, which is mostly volatility (#1175). This matters more here than in most units, because the result before costs is above 0 and the costs take nearly all of it.
- **Both legs at every hour.** The harness drops hourly bars that sit far from the day's contract (#4350): 714 of `HO`'s 13,701 and 55 of `CL`'s 13,917. The two futures share 12,791 bars, and 1,071 more have only `CL`. In those hours the pair can't trade as a pair.
- **Hourly bars of single contracts** with a stated roll. The YAML lists the wanted dataset, Databento's CME bars.
- **Analysts' forecasts of the report.** The seasonal mean is a crude stand-in for what the market expected.

A later unit could trade only after a large surprise, or hold the pair on daily bars. Both ideas come from this page's splits. So each would be a revision in this family, and would count this unit's trial.

## Literature

No literature issue was opened. The paper that the thesis cites has its page in `docs/literature/`. Two papers on the price reaction to petroleum reports already have open issues: Ye and Karali (2016, #1517) and Halova, Kurov and Kucher (2014, #1377). This run was unattended and read no external source.
