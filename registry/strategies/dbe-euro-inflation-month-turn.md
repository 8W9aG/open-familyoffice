## In brief

- **Claim:** Energy futures earn more for their risk unless euro-area inflation sped up five months before.
- **Rule:** Each month, hold DBE unless the euro HICP's 12-month rate rose in the month five months back, else bills.
- **Result:** Sharpe −0.33 against DBE's +0.16 from 2007 to 2026, with a drawdown of 84% against 87%; rejected.

## The claim

At the start of each month, hold DBE (the Invesco DB Energy Fund: WTI and Brent crude, heating oil, RBOB gasoline and natural gas futures) unless the euro area's 12-month inflation rate rose in the month five months before. Hold bills otherwise. This earns a higher Sharpe ratio than DBE bought and held, and the edge stays after 2020-01-01.

## The mechanism

Two effects point the same way.

- **Reversal.** Energy is a large part of the euro-area HICP, so a month in which inflation speeds up often shows a rise in energy prices that has already happened. A rise in front-month energy futures tends to reverse in part some months later, as supply and storage answer the price. The rule steps out of energy for the month that the edge points at.
- **Demand.** The euro area imports most of its oil and gas. When its inflation speeds up, the European Central Bank tightens and real incomes fall, so the demand for energy slows some months later.

The holders who buy energy after a rise that is already in the consumer prices lose to the rule. The euro HICP for a month is public in the middle of the next month, so the thesis is that the energy market takes more than that to price its news.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/CP0000EZ19M086NEST -> yahoo-finance/DBE`: lag 5, sign −1, Granger, monthly, q 1.3e-07. The draw (`draw-1216043555`) suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- The graph's Granger test reads each member's change from one month to the next, in economic time: the HICP's value for a month, as first published, sits at that month (`open_familyoffice/graph/graphs.py`, `changes`). Each test is one lag at a time. So the edge says: the HICP's one-month log change in month t − 5 predicts DBE's return in month t, with a negative sign.
- No ticker report covers DBE or the HICP. No paper is the source: the step from the edge to a rule is this thesis's own.
- A sibling: `uso-euro-inflation-easing` used the same build's edge to USO, with another rule (the 12-month rate against its value five months before). It was `rejected`, with a Sharpe ratio of +0.18 against USO's −0.05. This unit tests the other target, DBE, with a rule closer to the single lag that the graph tested. It is a new family, not a revision of that unit, because its target and its rule differ. The write-up says what that choice means for the deflated Sharpe ratio.

## What the dependency graph says

The thesis rests on one edge: the euro-area HICP predicts DBE at a lag of five months with a negative sign. The thesis agrees with the sign.

The HICP series is not seasonally adjusted, so its one-month change has a large seasonal part (January sales, the spring rise in package holidays). A rule on the raw one-month change would mostly time the calendar. So the rule reads the change in the 12-month rate over one month, which is close to the month's change less the same month's change one year before, with no seasonal part. The rule asks whether that was above zero five months before the month that it holds.

**The timing.** At the start of month t, the newest HICP value public is usually for month t − 2 (Eurostat publishes the full release about 17 days after the month). So the month t − 5 is three values back from the newest, and the month before it four values back. The harness counts a series' own values in a node that reads only the series (`registry/README.md`, *Offsets and clocks*).

## The exact rule

- Ticker: DBE, with distributions reinvested. Benchmark: DBE bought and held (the default).
- Rebalance: monthly, on daily bars.
- Signal: hold DBE unless `lag(return(series(fred.CP0000EZ19M086NEST), year), back) > lag(return(series(fred.CP0000EZ19M086NEST), year), before)`, with `year: 12`, `back: 3` and `before: 4`. That is, unless the HICP's 12-month rate, three values back from the newest public value, is above the rate four values back. Each value is read as it was public then.
- When DBE is held, it has the whole book. Else the book holds bills.
- No parameter was tuned. Twelve months is the usual window for an inflation rate. Three and four values back give the month t − 5 of the edge, with the release lag above.

## The result expected, and what refutes it

Expected: a Sharpe ratio above DBE's over the whole span, with a smaller largest loss, because the rule steps out of energy some months after euro inflation speeds up, as in late 2008 and late 2022. A one-month signal changes often, so the rule will trade more than the USO sibling, and costs will take part of the edge.

Refuted if the net Sharpe ratio is not above DBE's, or if the mean excess over DBE after 2020-01-01 is not above zero.

## The test

`uv run python scripts/backtest.py dbe-euro-inflation-month-turn`, on 2026-12-16. It ran on daily bars from 2007-02-02 to 2026-12-14 (4,998 bars), as the first trial of its family. The rule held DBE for 48% of the days, in 49 separate spells.

## The result

**Verdict: `rejected`.** The verdict reads only the 1,747 days after the graph's build of 2020-01-01, because the build saw every day before it (#2744). On that window, the deflated Sharpe ratio is 0.017 over 1 trial, against the level of 0.95. StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over DBE after costs and UK tax is −0.13% a day. So three gating checks failed.

| | The rule, net | DBE bought and held |
| --- | --- | --- |
| Return a year | −4.9% | +2.2% |
| Volatility | 18.4% | 28.5% |
| Sharpe ratio | −0.28 | +0.17 |
| Max drawdown | −82.4% | −86.8% |

| Span | Days | Sharpe, the rule | Sharpe, DBE | Mean excess a day, before tax |
| --- | --- | --- | --- | --- |
| Before 2020-01-01 | 3,251 | +0.11 | −0.01 | +0.008% |
| After 2020-01-01 | 1,747 | −0.66 | +0.56 | −0.123% |

**The after-the-source check.** After the build's date, the rule's Sharpe ratio is −0.66 against DBE's +0.56, with a mean excess of −0.123% a day. The edge did not hold out of sample: it turned against the rule.

**By year.** Before 2020, the rule was ahead of DBE in 2008 (−14% against −42%), 2010, 2011, 2014, 2015 and 2018, and behind in 2009, 2012, 2013 and 2016. After 2020 it lost most of the time. It held DBE through the crash of March and April 2020 (−49% against −26% for the year). It was out for much of the rally of 2021 and 2022 (+1% against +58%, and −4% against +34%), because euro inflation sped up while energy kept rising. In 2026 it lost 27% while DBE gained 84%.

**Did the thesis hold?** No. The net Sharpe ratio is below DBE's, and the mean excess after 2020-01-01 is below zero, so both refutation tests apply. The small edge before 2020 is the span that the graph saw. In 2021 and 2022, inflation sped up *because* energy rose, and energy went on rising for many months. So the reversal that the mechanism needs did not come at five months. The return before costs is not above zero either, so costs are not the cause.

## What it had to do without

- **The release lag is a model.** The rule takes the month t − 5 as three values back from the newest public value. That holds when Eurostat's full release comes about 17 days after the month. ALFRED's vintages of the HICP start late, so before them the harness estimates each first release from the series' usual lag (`registry/README.md`, *Offsets and clocks*).
- **A seasonal proxy.** The edge reads the raw one-month change of a series that is not seasonally adjusted. The rule reads the change in the 12-month rate in its place, so it does not time the calendar. That is a different signal from the one that the graph tested.
- **Its own family.** This unit and `uso-euro-inflation-easing` rest on one build's edges from the euro HICP to energy. They are two families, so each one's deflated Sharpe ratio counts one trial. Counted as one family of two, the bar would be higher, and the verdict here would not change.
- No other lag, window or threshold was tried.

## Datasets that would make it better

- **The euro-area HICP flash estimate** (Eurostat, free): it comes at the end of the month itself, about two weeks before the full release. It would read the signal sooner, but the edge's lag of five months is far longer than that, so the effect is small. Recorded under `wanted` in the spec.

## Literature issues

None. The thesis cites no paper, and `docs/literature/` already covers the graph's Granger method.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 24 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -5.79% | -5.65% |
| Sharpe ratio, net | -0.329 | -0.321 |
| Maximum drawdown | -84.5% | -84.1% |
| Costs, of capital | 47.2% | 46.0% |
| Deflated Sharpe ratio | 0.013 | 0.015 |

The verdict does not change.
