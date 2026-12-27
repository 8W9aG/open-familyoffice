# Crude futures while US crude stocks are low

## In brief

- **Claim:** CL earns more while US crude stocks are well below their five-year same-week mean than in other weeks.
- **Rule:** Each week, hold CL while EIA's crude stocks are more than 5% below that mean, else bills.
- **Result:** Sharpe +0.12 against CL's -0.05 from 2003 to 2026, with a drawdown of 44% against 99%; rejected.

## The claim

`CL`, the front-month WTI crude future, earns more in the weeks when US commercial crude stocks are well below their mean for the same week of the last five years than in the other weeks. So a rule that holds `CL` only in those weeks, and bills otherwise, earns more for its risk than `CL` bought and held.

## The mechanism

The theory of storage says that a low inventory leaves little to absorb a supply shock. Then the spot price can jump, and holders of the physical good pay a convenience yield to keep it. The futures curve goes into backwardation, so a long holder of the front contract earns a positive roll. Gorton, Hayashi and Rouwenhorst link low inventories to a higher risk premium in commodity futures. The holder of the future earns that premium from hedgers who sell forward to lock in a price. The comparison with the same week of the five years before takes out the seasonal builds in spring and draws in summer, which the market expects and which carry no news.

Who loses: producers and other short hedgers who pay a premium for insurance when stocks are thin.

## The sources

- **Main source:** the first idea in `docs/tickers/CL.md`, the research report on `CL`, with `data_through: 2026-12-15`. The report read the full history up to that day, so the idea carries hindsight, and the backtest splits at that date (`source.sample_end`).
- **The theory:** Gorton, Hayashi and Rouwenhorst (2013), "The fundamentals of commodity futures returns". Its review is still open (#1486), and this unattended run read no outside page, so this thesis gives no sample end or publication date for it. `docs/literature/commodity-futures-facts.md` reviews the earlier paper by Gorton and Rouwenhorst (2006), on the premium of a commodity index.
- **The same idea on other units:** `crude-stocks-yoy-uso-weekly` held `USO` while crude stocks were below their level 52 reports before, and was rejected (Sharpe −0.31 against `USO`'s +0.02). `distillate-stocks-low-ho-cl-weekly` used the same five-year same-week mean for distillate stocks, on `HO` against `CL`, and was rejected. This unit differs from both: it holds the back-adjusted `CL` series, not `USO`, and it compares with five years of the same week, not one.

## What the dependency graph says

Section 4 of `docs/tickers/CL.md` says the latest build has no usable edge into `CL`. The draw's suggested edges (into `6E`, `MGC` and `HE`) do not touch crude. So the thesis uses no edge, and neither agrees nor disagrees with the graph.

## The exact rule

- Each week, read the `stocks` field of `macro-calendar`'s `wpsr.crude`, the last EIA Weekly Petroleum Status Report visible when the rule acts.
- Compute the mean of the stocks 52, 104, 156, 208 and 260 reports back.
- Hold `CL` long while 5 × (stocks − that mean) / stocks is below −0.25, that is, while stocks are more than 5% below the mean, measured against the stocks. Hold three-month bills otherwise.
- Parameters: the lags of 52 to 260 reports and the limit of 5%, both taken from `distillate-stocks-low-ho-cl-weekly` without a search.
- The report's archive starts on 3 August 2011, so the gate has a value only from about August 2016. The rule holds bills before then.
- Benchmark: `CL` bought and held.

## The result expected, and what refutes it

Expected: a small gain at most. The yearly comparison on `USO` failed, and much of the storage premium should show in the curve's roll, which the back-adjusted series keeps but `USO` paid away. If the theory holds, the held weeks' mean return beats the other weeks' and the rule's Sharpe ratio beats `CL`'s.

Refuted if `CL`'s mean weekly return in the low-stock weeks is not above its mean in the other weeks after costs, or if the rule fails the deflated Sharpe ratio, or if the edge does not hold after `data_through`.

## The result

`uv run python scripts/backtest.py crude-stocks-low-cl-weekly` ran on 2026-12-17, from 2016-08-02 to 2026-12-16 (2,608 days, `backtests/crude-stocks-low-cl-weekly.json`). The verdict is **rejected**.

- **Net:** +1.9% a year at a volatility of 20.7%, Sharpe +0.07, largest loss 43.6%. `CL` bought and held lost 1.6% a year at a volatility of 47.0%, Sharpe +0.16, largest loss 89.9%.
- **Checks failed:** the deflated Sharpe ratio (0.593 against 0.95, over 1 trial), StepM on alpha, and the excess over the benchmark after costs and tax. The look-ahead oracle, the drawdown cap and the position check passed.
- **Time in the market:** 23.8% of the days, in 15 spells. The gate first opened on 2021-06-22, because the stocks stayed above their five-year mean through the glut of 2016 to 2021. The longest spell ran from June 2021 to September 2022, through the rise in crude after Russia's invasion of Ukraine. Every other spell lasted a few days to a few months, from late 2022 to mid-2026.
- **The held weeks against the other weeks:** on the held days, `CL`'s mean daily return was about +0.056% (standard error 0.107%), against +0.034% (standard error 0.068%) on the other days. The gap is a fifth of a standard error. The harness's own numbers say the same: on the days in the market, the rule earned +0.037% a day after costs, against `CL`'s +0.046% on those days. A random choice of days at the same exposure does as well (null p-value 0.48).
- **After the source:** the source's date is the report's `data_through`, 2026-12-15, so only one day comes after it. The check is too short to say anything.

So the thesis did not hold. The low-stock weeks were not better than the other weeks by a margin that the noise could not explain. The rule's lower drawdown comes from its time out of the market, not from the gate. This agrees with `crude-stocks-yoy-uso-weekly` and `distillate-stocks-low-ho-cl-weekly`, which also found no premium in the stock level.

## What it did without

- **The curve.** The theory ties low stocks to backwardation and a positive roll. The back-adjusted front-month series keeps the roll's gain, but it can't show the curve's shape. So the rule can't ask whether the curve had already priced the low stock.
- **A short sample.** The archive of the EIA report starts in August 2011, so the five-year mean starts in August 2016. The gate opened only from mid-2021, so the held weeks are few and one episode, 2021 to 2022, makes most of them.
- **The paper.** Gorton, Hayashi and Rouwenhorst (2013) is still not reviewed (#1486). So the rule uses its idea but not its own measure or threshold. The 5% limit came from `distillate-stocks-low-ho-cl-weekly`, with no search.

## Literature issues opened

None. The paper the thesis rests on already has an open review issue (#1486), and `docs/literature/commodity-futures-facts.md` covers the earlier paper by Gorton and Rouwenhorst.

## Rerun with the reports from before August 2011 (2026-12-27, #1501)

The series of EIA's petroleum report in `macro-calendar` now start in July 1998, not on 3 August 2011. So this test covers more years. The rule and its parameters are the same. The remarks above on where the archive starts, and the figures above, except *In brief*, are of the earlier run.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Test's span | 2016-08-02 to 2026-12-16 | 2003-07-22 to 2026-12-23 |
| Return a year, net | +1.81% | +2.23% |
| Sharpe ratio, net | +0.069 | +0.101 |
| Maximum drawdown | -44.1% | -44.1% |
| Benchmark's return a year | -1.70% | -8.74% |
| Benchmark's Sharpe ratio | +0.154 | -0.048 |
| Time in market | 23.8% | 15.2% |
| Deflated Sharpe ratio | 0.587 | 0.687 |

The verdict does not change.

## Rerun with the values as first published (2026-12-27, #1502)

EIA's crude stocks counted the oil on producers' leases until October 2016, and then EIA took it out of the whole history. The first tests read the lower, restated values from the start. `wpsr.crude` now holds each week as its report printed it, and the restated value from the report of 13 October 2016. The rule and its parameters are the same. The figures above, except *In brief*, are of the earlier runs.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.23% | +2.55% |
| Sharpe ratio, net | +0.101 | +0.119 |
| Maximum drawdown | -44.1% | -44.1% |
| Deflated Sharpe ratio | 0.687 | 0.717 |

The verdict does not change.
