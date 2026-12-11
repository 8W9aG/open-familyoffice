# High-yield bonds unless euro-area money-market rates have risen

At the start of each quarter, hold HYG (the iShares high-yield corporate bond ETF), with its coupons reinvested, unless the euro area's three-month interbank rate is higher than six months before. Hold bills while it is higher. From 2007 to now, this earns a higher Sharpe ratio than HYG bought and held, with a smaller largest loss, and the edge stays after 2020.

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
