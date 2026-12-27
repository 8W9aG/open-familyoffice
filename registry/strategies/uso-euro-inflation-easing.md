# Crude oil while euro-area inflation is not speeding up

Draw `draw-1212071814`: an explore draw for a monthly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** Front-month crude oil earns more for its risk while euro-area inflation is not speeding up than while it is.
- **Rule:** Each month, hold USO while the euro HICP's 12-month rate is not above its rate five months before, else bills.
- **Result:** Sharpe +0.19 against USO's −0.05 from 2006 to 2026, with a drawdown of 82% against 98%; rejected.

## The claim

At the start of each month, hold USO (the United States Oil Fund, front-month WTI crude oil futures) when the euro area's 12-month inflation rate is not above its rate five months before. Hold bills otherwise. This earns a higher Sharpe ratio than USO bought and held, and the edge stays after 2020-01-01.

## The mechanism

Two effects point the same way.

- **Demand.** The euro area imports almost all of its crude oil. When its inflation speeds up, the European Central Bank tightens, and real incomes fall, so the demand for oil slows some months later.
- **Reversal.** Energy is a large part of the HICP, so inflation that speeds up often shows a rise in oil that has already happened. A rise in front-month crude tends to reverse in part, as supply answers the price. The rule steps out after a rise has fed through to consumer prices.

The holders who buy crude after a rise that is already in the consumer prices lose to the rule. The euro HICP for a month is published in the middle of the next month, so the thesis is that the crude market takes more than that to price its news.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/CP0000EZ19M086NEST -> yahoo-finance/USO`: lag 5, sign −1, Granger, monthly, q 3.2e-09. A rise of the euro-area HICP predicts a lower USO return five months later. The draw suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says. The same build found the edge to DBE, the energy fund, with the same lag and sign (q 1.3e-07).
- No ticker report covers USO or the HICP. No paper is the source: the step from the edge to a rule is this thesis's own.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: the euro-area HICP predicts USO at a lag of five months with a negative sign. The thesis agrees with the sign. The series is not seasonally adjusted, so the rule reads the 12-month rate, which has no seasonal part, and compares it with the rate five months before, the edge's lag. So it asks whether inflation sped up over the last five months.

## The exact rule

- Ticker: USO. Benchmark: USO bought and held (the default).
- Rebalance: monthly, on daily bars.
- Signal: `return(series(fred.CP0000EZ19M086NEST), year) <= lag(return(series(fred.CP0000EZ19M086NEST), year), months)`, with `year: 12` and `months: 5`. The HICP's rise over its last twelve monthly values is not above that rise as it was five values before. Each value is read as it was public then.
- When the signal holds, hold USO with the whole book. Else hold bills.
- No parameter was tuned. Twelve months is the usual window for an inflation rate, and five is the edge's lag.

## The result expected, and what refutes it

Expected: a Sharpe ratio above USO's over the whole span, with a smaller largest loss, because the rule steps out of crude when euro inflation speeds up, as in 2008 and 2022.

Refuted if the net Sharpe ratio is not above USO's, or if the mean excess over USO after 2020-01-01 is not above zero.

## The test

`uv run python scripts/backtest.py uso-euro-inflation-easing`, on 2026-12-12. It ran on daily bars from 2006-05-02 to 2026-12-11 (5,187 bars), as the first trial of its family. The rule held USO for 53% of the days.

## The result

**Verdict: `rejected`.** The verdict reads only the 1,746 days after the graph's build of 2020-01-01, because the build saw every day before it (#2744). On that window, the deflated Sharpe ratio is 0.947 over 1 trial, just below the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. But the mean excess over USO after costs and UK tax is −0.000038 a day, not above 0. So two gating checks failed.

| | The rule, net | USO bought and held |
| --- | --- | --- |
| Return a year | +3.2% | −7.0% |
| Volatility | 24.7% | 37.3% |
| Sharpe ratio | +0.18 | −0.05 |
| Max drawdown | −81.6% | −98.2% |

| Span | Days | Sharpe, the rule | Sharpe, USO | Mean excess a day, before tax |
| --- | --- | --- | --- | --- |
| Before 2020-01-01 | 3,441 | +0.02 | −0.21 | +0.029% |
| After 2020-01-01 | 1,746 | +0.73 | +0.30 | +0.018% |

**The after-the-source check.** After the build's date, the rule's Sharpe ratio is +0.73 against USO's +0.30, with a mean excess of +0.018% a day before tax. So the edge kept its sign out of sample. After UK tax, the mean excess on that window is negative, and that decides the verdict.

**Did the thesis hold?** In part. The rule's Sharpe ratio is above USO's over the whole span and in each half, and its largest loss is smaller, as expected. The excess before tax is above zero after 2020, so the thesis's own refutation test passes before tax. It fails after costs and tax, which is what the harness gates on. The rule was out of crude from November 2007 to December 2008 and from February to June 2020, so it missed the crashes of 2008 and 2020. But it held USO from January 2013 to August 2015, while euro inflation was slowing, and so through the fall of 2014. So its largest loss is still −82%, and it is not a sure hedge against a collapse in crude.

Other checks, which are warnings only: the in-market return does not beat a random hold of the same exposure (null p-value 0.134), so the gain comes mostly from the time out of the market. The mean excess over GLD, the competitor, is negative. The lower tail exponent is 2.62, so errors from kurtosis may not hold.

## What the unit had to do without

- USO rolls the front-month WTI future, and loses to contango. Its −98% drawdown is mostly roll loss. A spot or a longer-dated crude series would test the signal on the price of oil, not on the roll.
- The rule reads the HICP when Eurostat publishes the full release, about two weeks after the month. Eurostat's flash estimate comes at the end of the month itself, two weeks earlier.
- The rule is one threshold on one series. No other lag or window was tried.

## Literature

No paper was cited, so no literature issue was opened.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.20% | +3.31% |
| Sharpe ratio, net | +0.185 | +0.190 |
| Maximum drawdown | -81.6% | -81.6% |
| Costs, of capital | 13.6% | 10.9% |
| Deflated Sharpe ratio | 0.942 | 0.946 |

The verdict does not change.
