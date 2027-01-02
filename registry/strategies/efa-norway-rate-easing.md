# Developed markets outside the US unless Norway's money-market rates have risen

## In brief

- **Claim:** EFA earns more for its risk unless Norway's money-market rates rose over the last six months.
- **Rule:** Each quarter, hold EFA unless Norway's three-month interbank rate is above its value six months before, else bills.
- **Result:** Sharpe +0.55 against EFA's +0.34 from 2001 to 2026, with a drawdown of 31% against 61%; rejected.

## The claim

At the end of each quarter, hold EFA (the iShares MSCI EAFE ETF, of developed-market stocks outside North America), with its dividends reinvested, unless Norway's three-month interbank rate is higher than six monthly values before. Hold bills while it is higher. From 2001 to now, this earns a higher Sharpe ratio than EFA bought and held, with a smaller largest loss, and the edge stays after 2020.

## The mechanism

Norway is a small open economy whose central bank, Norges Bank, sets its rate on oil prices, global demand and imported inflation. Its three-month interbank rate (NIBOR) rises when global growth and prices run hot, and it often moves before the larger central banks do. The thesis is that a rise in it marks a global tightening cycle. Such a cycle raises the cost of credit, lowers the value of future earnings and comes before slower growth in the economies that make up EFA. EFA's price takes some months to show this. The OECD's monthly rate for a month is public in the month after, so the rule reads it with a delay. The holders who stay in EFA through a tightening cycle lose to the rule.

This is also a test of a weakness found in `efa-euro-rate-easing`. There, the euro rate was near or below zero from 2014 to 2018, and rises of a few hundredths of a percent kept the rule in bills for almost all of those years. Norway's rate stayed above zero for all but a short time in 2020 and 2021, so a rise in it is less often noise around zero.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/IR3TIB01NOM156N -> yahoo-finance/EFA`: lag 5, sign −1, Granger, monthly, q 6.5e-08. A rise of Norway's rate predicts a lower EFA return five months later. The draw `draw-1215222928` suggested this edge first. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- `efa-euro-rate-easing` (rejected) tested the same form of rule on EFA with the euro-area rate. It names the Norway edge and did not use it. This unit holds the same asset with the same form of rule and another edge of the same cycle, so it is a trial in that unit's family (`family: efa-euro-rate-easing`), as `hyg-euro-rate-easing` is in `hyg-uk-rate-easing`'s.
- No ticker report covers EFA or IR3TIB01NOM156N. No paper is the source: the step from the edge to a rule is this thesis's own. This run is unattended, so no paper was searched for it.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: IR3TIB01NOM156N predicts EFA at a lag of five months with a negative sign. The same build found edges from Norway's rate to IVV (q 1.3e-04) and from the UK's rate to EFA (q 3.7e-06), each with a negative sign. The thesis agrees with the sign of the edge it uses, and uses no other edge. The rule reads the edge as the change of the rate over six monthly values, not as one month's change, so that it covers the five-month lag, and so that one month's noise does not move the book.

## The exact rule

- Ticker: EFA, with dividends reinvested. Benchmark: EFA bought and held (the default).
- Rebalance: quarterly, on daily bars.
- Signal: `difference(series(fred.IR3TIB01NOM156N), lag(series(fred.IR3TIB01NOM156N), months)) > $zero`, with `months: 6` and `zero: 0`. Each value is read as it was public then.
- When the signal holds, hold bills. Else hold EFA with the whole book.
- No parameter was tuned. Six months is the value that `efa-euro-rate-easing` and `hyg-uk-rate-easing` used. The quarterly rebalance is the draw's horizon.

## The result expected, and what refutes it

Expected: a Sharpe ratio above EFA's from 2001, with a smaller largest loss, because the rule steps out in 2005 to 2008, when Norges Bank raised its rate from 1.75% to 5.75%, and in 2022 and 2023, when it raised its rate from 0% to 4.5%. The rule may lose in 2010 and 2011, when Norway raised its rate while EFA rose, and in 2023, when EFA rose while the rate still rose. A quarterly rebalance reacts later than a weekly one, so the rule may hold EFA longer into a fall.

Refuted if the net Sharpe ratio is not above EFA's, or if the largest loss is not smaller, or if the mean excess over EFA after 2020-01-01 is not above zero.

## The test

`uv run python scripts/backtest.py efa-norway-rate-easing --family`, on 2026-12-15. It ran on daily bars from 2001-10-02 to 2026-12-14 (6,341 bars), as the second trial of the `efa-euro-rate-easing` family. The same run reran `efa-euro-rate-easing`, whose record now counts 2 trials. Its verdict stays `rejected` (DSR 0.386). The spec states the signal as `not (difference(...) > $zero)`, which holds EFA when the rate is not higher than six monthly values before. This is the rule of the thesis, written as the condition to hold.

## The result

**Verdict: `rejected`.** The verdict reads only the 1,747 days after the graph's build of 2020-01-01 (#2744). On that window, the deflated Sharpe ratio is 0.949 over 2 trials, just below the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. The Sharpe ratio over bills beats EFA's by 0.012 a day, so the excess check passes. The look-ahead oracle was caught. The DSR alone sets the label. The numbers below are for the whole span, as a report.

| | The rule, net | EFA bought and held |
| --- | --- | --- |
| Return a year | +7.2% | +6.3% |
| Volatility | 12.7% | 20.6% |
| Sharpe ratio | +0.50 | +0.35 |
| Max drawdown | −30.7% | −61.4% |

The rule was in EFA for 52% of the time, with a beta of 0.38 to it. Its costs took 2% of its Sharpe ratio before costs. In the market, it earned no more than EFA: the in-market excess over EFA is slightly below zero. The exposure null's p-value is 0.054, just above 0.05, so it does not qualify for the shared pool. The FF5 and momentum alpha is +0.029 ± 0.021, under two standard errors. So the higher Sharpe ratio comes from when the rule is out of EFA, not from choosing better days inside the market.

**After the source.** From 2020-01-01, the edge's out-of-sample span (1,747 bars), the rule's Sharpe ratio is +1.20 against EFA's +0.54, with a mean excess of +0.009% a day. Before 2020 it is +0.51 against +0.41. The edge held after the build that found it, but on few events. Norges Bank raised its rate in 2019, so the rule held bills through the first half of 2020 and missed the Covid crash: it gained 20% in 2020 against EFA's 7%. It went back into EFA in July 2020, after the cuts of March 2020. It held bills from January 2022 to the end of 2024, so it missed EFA's fall of 15% in 2022 and its rise of 18% in 2023. It held EFA from 2025 to July 2026.

**Did the thesis hold?** Its three tests pass. The net Sharpe ratio is above EFA's, the largest loss is half of EFA's, and the mean excess over EFA after 2020-01-01 is above zero. But the result does not clear the project's level of evidence: the DSR is 0.949 over 2 trials. Most of the gain after 2020 comes from one event, the Covid crash, which the rule missed because of a rate rise in 2019 that had no link to the virus. Before 2020 the gain comes from 2008, when the rule held bills from mid-2005 to the end of 2008. It also missed 2006 and 2007, when EFA gained 25% and 10%. Norway's rate did what the euro rate could not do from 2014 to 2018: it fell in 2015 and 2016, so the rule held EFA from 2012 to 2017, as the thesis expected. The quarterly rebalance did not hurt: it trades less than the weekly euro rule and its costs are smaller. A trial of the UK's edge would be the third of the family, and is not run here.

## What it had to do without

- The OECD's monthly rate is an average over the month, and it is public a month later, so a change shows up in it later than in a daily rate. The `wanted` entry asks for Norges Bank's daily rates.
- EFA starts in 2001, so the test covers only three Norwegian tightening cycles: 2005 to 2008, 2010 to 2011, and 2018 to 2023.
- Norway is not in EFA. The rule uses its rate only as a sign of the global cycle, and the test can't tell this sign from luck on one or two events.

## Literature issues

None. The thesis cites no paper, only the dependency graph's build as of 2020-01-01, and no web source was read in this unattended run.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The old run read a stale rate where ALFRED kept no vintage: until 2018 for the euro, for months in 2013 and 2014 for the other currencies, and in 2022 and 2023 for the franc. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.23% | +7.74% |
| Sharpe ratio, net | +0.504 | +0.547 |
| Maximum drawdown | −30.7% | −30.7% |
| Deflated Sharpe ratio | 0.949 | 0.949 |

The verdict does not change.
