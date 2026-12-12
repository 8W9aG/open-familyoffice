# High-yield bonds unless UK money-market rates have risen

## In brief

- **Claim:** High-yield bonds earn more for their risk unless UK money-market rates rose over the last six months.
- **Rule:** Each quarter, hold HYG unless the UK's three-month interbank rate is above its value six months before, else bills.
- **Result:** Sharpe +0.32 against HYG's +0.26 from 2007 to 2026, with a drawdown of 29% against 35%; rejected.

## The claim

At the start of each quarter, hold HYG (the iShares high-yield corporate bond ETF), with its coupons reinvested, unless the UK's three-month interbank rate is higher than six months before. Hold bills while it is higher. From 2007 to now, this earns a higher Sharpe ratio than HYG bought and held, with a smaller largest loss, and the edge stays after 2020.

## The mechanism

A rise of short rates outside the US tightens the funding of the banks and funds that hold and finance risky credit across borders. The UK's three-month interbank rate follows the Bank of England's rate, and it rises when the Bank tightens, often in the same cycle as the Fed. Tighter funding makes leveraged holders sell risky bonds and makes issuers pay more to refinance, so high-yield spreads widen some months after. The OECD's monthly rate for a month is public in the month after, so the rule reads it with a delay. The thesis is that high-yield prices take more than that delay to show the news. The holders who stay in high yield through a tightening cycle lose to the rule.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/IR3TIB01GBM156N -> yahoo-finance/HYG`: lag 5, sign −1, Granger, monthly, q 9.4e-15. A rise of the UK rate predicts a lower HYG return five months later. The draw suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- The same build also found `fred/IR3TIB01EZM156N -> yahoo-finance/HYG` (lag 4, sign −1, q 4.4e-05). The rule does not use it. It is a second sign of the same cycle, and the UK edge has the smaller q.
- No ticker report covers HYG or IR3TIB01GBM156N. No paper is the source: the step from the edge to a rule is this thesis's own. This run is unattended, so no paper was searched for it.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: IR3TIB01GBM156N predicts HYG at a lag of five months with a negative sign. The thesis agrees with the sign. The rule reads the edge as the change of the rate over six monthly values, not as one month's change, so that it covers the five-month lag and a quarter's hold together, and so that one month's noise does not move the book.

## The exact rule

- Ticker: HYG, with dividends reinvested. Benchmark: HYG bought and held (the default).
- Rebalance: quarterly, on daily bars.
- Signal: `difference(series(fred.IR3TIB01GBM156N), lag(series(fred.IR3TIB01GBM156N), months)) > $zero`, with `months: 6` and `zero: 0`. Each value is read as it was public then.
- When the signal holds, hold bills. Else hold HYG with the whole book.
- No parameter was tuned. Six months is two quarters, the first span that covers the edge's lag of five.

## The result expected, and what refutes it

Expected: a Sharpe ratio above HYG's from 2007, with a smaller largest loss, because the rule steps out in 2022, when the Bank of England raised its rate from 0.1% to 3.5%. It may also step out in 2007 and 2008, as the rate rose in 2007.

Refuted if the net Sharpe ratio is not above HYG's, or if the largest loss is not smaller, or if the mean excess over HYG after 2020-01-01 is not above zero.

## The test

`uv run python scripts/backtest.py hyg-uk-rate-easing`, on 2026-12-11. It ran on daily bars from 2007-07-03 to 2026-12-10 (4,892 bars), as the first trial of its family. The spec states the signal as `not (difference(...) > $zero)`, which holds HYG when the rate is not higher than six monthly values before. This is the rule of the thesis, written as the condition to hold.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.921 over 1 trial, below the level of 0.95. StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over HYG after costs and tax is above zero, and the look-ahead oracle was caught.

**Protocol version 8 (#2744).** From 2026-12-11, the verdict reads only the 1,746 days after the graph's build of 2020-01-01. The build saw every day before it. On that window, the deflated Sharpe ratio is 0.631 over 2 trials, below the level of 0.95. StepM does not reject a zero alpha. The mean excess after costs and tax is +0.0066% a day. The verdict is `rejected`. The numbers below are for the whole span, as a report.

| | The rule, net | HYG bought and held |
| --- | --- | --- |
| Return a year | +3.8% | +3.8% |
| Volatility | 7.7% | 10.8% |
| Sharpe ratio | +0.32 | +0.26 |
| Max drawdown | −28.8% | −35.2% |

The rule was in HYG for 51% of the time, with a beta of 0.51 to it. Its costs took 2% of its Sharpe ratio before costs. In the market, it earned no more than HYG: the in-market excess over HYG is slightly below zero, and the exposure null's p-value is 0.236. So the higher Sharpe ratio comes from holding HYG only half of the time, not from choosing the better half.

**After the source.** From 2020-01-01, the edge's out-of-sample span (1,745 bars), the rule's Sharpe ratio is +0.56 against HYG's +0.31, with a mean excess of +0.005% a period. Before 2020 it is +0.50 against +0.44, with a mean excess below zero. The rule held bills through 2022 and 2023, when the Bank of England raised its rate, and that is most of the gain after 2020.

**Did the thesis hold?** On its own three tests, yes: the net Sharpe ratio is above HYG's, the largest loss is smaller, and the mean excess after 2020 is above zero. But the harness rejects it, because one trial with a Sharpe ratio of +0.32 over 19 years is not enough evidence. The largest loss, from 2008-05-01 to 2009-03-09, came while the rule held HYG: the UK rate fell from early 2008, so the rule went back into HYG before the worst of the crisis. A falling rate in a crisis is a sign of stress, not of easy funding, and the rule cannot tell the two apart.

## What it had to do without

- HYG starts in 2007, so the test has only about one and a half credit cycles before 2020. VWEHX, from 1980, would cover more cycles, but the graph's edge was found on HYG.
- The OECD's monthly rate is an average over the month, so a change shows up in it later than in a daily rate.
- The euro area's edge (`IR3TIB01EZM156N`, lag 4) was not used, so that the test is of one edge.

## Literature issues

None. The thesis cites no paper, only the dependency graph's build as of 2020-01-01, and no web source was read in this unattended run.
