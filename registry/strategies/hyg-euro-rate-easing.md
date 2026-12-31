# High-yield bonds unless euro-area money-market rates have risen

At the start of each quarter, hold HYG (the iShares high-yield corporate bond ETF), with its coupons reinvested, unless the euro area's three-month interbank rate is higher than six months before. Hold bills while it is higher. From 2007 to now, this earns a higher Sharpe ratio than HYG bought and held, with a smaller largest loss, and the edge stays after 2020.

## In brief

- **Claim:** High-yield bonds earn more for their risk unless euro-area money-market rates rose over the last six months.
- **Rule:** Each quarter, hold HYG unless the euro area's three-month interbank rate is above its value six months before, else bills.
- **Result:** Sharpe +0.36 against HYG's +0.26 from 2007 to 2026, with a drawdown of 23% against 35%; rejected.

## The mechanism

A rise of short rates outside the US tightens the funding of the banks and funds that hold and finance risky credit across borders. The euro area's three-month interbank rate follows the European Central Bank's rates and the banks' own funding stress. It rises when the ECB tightens, as in 2005 to 2008, in 2011 and in 2022 to 2023. Tighter funding makes leveraged holders sell risky bonds, and makes issuers who borrow in both currencies pay more to refinance, so US high-yield spreads widen some months after. The OECD's monthly rate for a month is public in the month after, so the rule reads it with a delay. The thesis is that high-yield prices take more than that delay to show the news. The holders who stay in high yield through a tightening cycle lose to the rule.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/IR3TIB01EZM156N -> yahoo-finance/HYG`: lag 4, sign −1, Granger, monthly, q 4.4e-05. A rise of the euro rate predicts a lower HYG return four months later. The draw suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- `hyg-uk-rate-easing` tested the same rule with the UK's rate, from the edge `fred/IR3TIB01GBM156N -> yahoo-finance/HYG`, and was rejected. Its write-up named this euro edge as a second sign of the same cycle. So this unit is a second trial of that family, and its spec sets `family: hyg-uk-rate-easing`. The deflated Sharpe ratio then counts both trials.
- No ticker report covers HYG or IR3TIB01EZM156N. No paper is the source: the step from the edge to a rule is this thesis's own.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: IR3TIB01EZM156N predicts HYG at a lag of four months with a negative sign. The thesis agrees with the sign. The rule reads the edge as the change of the rate over six monthly values, the same span as in `hyg-uk-rate-easing`. Six months covers the four-month lag and a quarter's hold together. Only the series changes from the first trial, so that the trial adds no new parameter.

## The exact rule

- Ticker: HYG, with dividends reinvested. Benchmark: HYG bought and held (the default).
- Rebalance: quarterly, on daily bars.
- Signal: `difference(series(fred.IR3TIB01EZM156N), lag(series(fred.IR3TIB01EZM156N), months)) > $zero`, with `months: 6` and `zero: 0`. Each value is read as it was public then.
- When the signal holds, hold bills. Else hold HYG with the whole book.
- No parameter was tuned. The span of six months comes from the first trial of the family.

## The result expected, and what refutes it

Expected: a Sharpe ratio above HYG's from 2007, with a smaller largest loss. The rule should step out in 2022 and 2023, when the ECB raised its deposit rate from −0.5% to 4%. The euro rate rose in 2007 and to the middle of 2008, so the rule may also hold bills into the first part of the crisis. Like the UK rate, the euro rate fell from late 2008, so the rule may go back into HYG before the worst of the crisis, as the first trial did.

Refuted if the net Sharpe ratio is not above HYG's, or if the largest loss is not smaller, or if the mean excess over HYG after 2020-01-01 is not above zero.

## The test

`uv run python scripts/backtest.py hyg-euro-rate-easing --family`, on 2026-12-11. It ran on daily bars from 2007-07-03 to 2026-12-10 (4,892 bars), as the second trial of the family `hyg-uk-rate-easing`. The run also reran `hyg-uk-rate-easing`, so its record now counts two trials. Its verdict stays `rejected`. The spec states the signal as `not (difference(...) > $zero)`, which holds HYG when the rate is not higher than six monthly values before. This is the rule of the thesis, written as the condition to hold.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.924 over 2 trials, below the level of 0.95. StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over HYG after costs and tax is slightly below zero. The harness caught its look-ahead oracle.

**Protocol version 8 (#2744).** From 2026-12-11, the verdict reads only the 1,746 days after the graph's build of 2020-01-01. The build saw every day before it. On that window, the deflated Sharpe ratio is 0.533 over 2 trials, below the level of 0.95. StepM does not reject a zero alpha. The mean excess after costs and tax is +0.0038% a day. The verdict is `rejected`. The numbers below are for the whole span, as a report.

| | The rule, net | HYG bought and held |
| --- | --- | --- |
| Return a year | +3.6% | +3.8% |
| Volatility | 6.7% | 10.8% |
| Sharpe ratio | +0.33 | +0.26 |
| Max drawdown | −22.5% | −35.2% |

The rule held HYG for 37% of the time, with a beta of 0.38 to it. Its costs took 2% of its Sharpe ratio before costs. When it held HYG, it earned no more than HYG did: the in-market excess over HYG is slightly below zero, and the exposure null's p-value is 0.193. So, as in the first trial, the higher Sharpe ratio comes from holding HYG for part of the time, not from choosing the better part.

The rule held HYG in these spans: 2008-04 to 2008-07, 2009-01 to 2010-10, 2012-04 to 2013-07, 2019-10 to 2020-07, 2020-10 to 2022-04, and 2024-07 to 2026-04. It holds bills now. It held bills from 2008-07 to 2009-01, when HYG lost 15%. The largest loss, from 2008-05-01 to 2009-03-09, came partly while it held HYG before 2008-07 and after 2009-01. As in the first trial, the euro rate fell in the crisis, so the rule went back into HYG before the lowest point.

**A hole in the data.** ALFRED records no vintage of `IR3TIB01EZM156N` with the values for 2014-01 to 2017-10 until 2018-01-03. So from 2014 to 2018 the rule read the value for 2013-12 as the latest. That value was higher than six months before, so the rule held bills. In fact the rate fell below zero in these years. In 2014 to 2018 HYG returned +12.8% and the rule +1.4%. So this test does not show what the rule would have done from 2014 to 2018. The OECD published these values at the time, so the hole is in the record, not in what the market knew. Issue #2764 records the hole and its effect on the other units that read the series. Since 2027-01-01 the store fills it, and the last section has the new numbers.

**After the source.** From 2020-01-01, the edge's out-of-sample span (1,745 bars), the rule's Sharpe ratio is +0.47 against HYG's +0.31, with a mean excess above zero. Before 2020 it is +0.61 against +0.44, with a mean excess below zero. The rule held bills from 2022-04 to 2024-07, while the ECB raised its rates. In that span it returned +10.2% and HYG +3.7%, which is most of the gain after 2020.

**Did the thesis hold?** On its own three tests, yes: the net Sharpe ratio is above HYG's, the largest loss is smaller, and the mean excess after 2020 is above zero. But the harness rejects it. Two trials with a Sharpe ratio near +0.33 over 19 years are not enough evidence, and the rule earns no more than HYG when it holds it. The euro rate gives almost the same result as the UK rate. So the family's result is a sign of a cycle in rates that both series follow, not of something special to the euro area. The data hole from 2014 to 2018 makes this test weaker than its first trial.

## What it had to do without

- HYG starts in 2007, so the test has only about one and a half credit cycles before 2020. VWEHX, from 1980, would cover more cycles, but the graph's edge was found on HYG.
- The OECD's monthly rate is an average over the month, so a change shows up in it later than in a daily rate. The `wanted` entry names the ECB's daily rates.
- ALFRED has no vintage of the series for 2014 to 2017 (#2764), so the rule read a stale value for four years. Since 2027-01-01 the store dates those values by an estimate.

## Literature issues

None. The thesis cites no paper, only the dependency graph's build as of 2020-01-01.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The rule now holds HYG from 2014-10 to 2018-01, where the stale rate kept it in bills. In 2014 to 2017 it returns +10.3% against HYG's +12.7%, where it returned +1.3%. So the section on the hole above, its spans and its first numbers describe the run before this one. The rule still earns no more than HYG when it holds it, so the thesis stays rejected. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.55% | +4.00% |
| Sharpe ratio, net | +0.324 | +0.359 |
| Maximum drawdown | −22.6% | −22.6% |
| Deflated Sharpe ratio | 0.276 | 0.276 |

The verdict does not change.
