# High-yield bonds unless UK money-market rates have risen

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
