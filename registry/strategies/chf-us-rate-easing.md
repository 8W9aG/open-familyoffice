# The Swiss franc against the dollar unless US money-market rates have risen

## The claim

At the end of each month, hold CHFUSD (the Swiss franc, bought with US dollars) unless the US three-month interbank rate is higher than three monthly values before. Hold bills while it is higher. From the start of the data to now, this earns a higher Sharpe ratio than CHFUSD bought and held, with a smaller largest loss, and the edge stays after 2020.

## The mechanism

A rise of US short rates makes the dollar pay more against the franc, whose rates have been low for most of the sample. Investors who fund in francs and hold dollars earn more, so money flows to the dollar and the franc weakens. The Federal Reserve raises its rates in steps over many months, and the market does not price the whole path at the first step, so a rise that has begun tends to go on and to keep the dollar firm. When US rates fall or stay flat, the dollar's yield edge shrinks and the franc, a haven currency, tends to gain. The holders of francs who stay in through a US tightening cycle lose to the rule. The rule also avoids paying the negative carry of a long franc position while the US rate gap widens.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/IR3TIB01USM156N -> yahoo-finance/CHFUSD=X`: lag 2, sign −1, Granger, monthly, q 1.6e-15. A rise of the US three-month rate predicts a lower CHFUSD return two months later. The draw suggested this edge. The build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- The draw also suggested edges to CHFUSD from USDCHF and from FRED's DEXSZUS, each at lag 4 on daily data with a negative sign. These are the same price quoted the other way, so they say the pair reverts over a few days. They do not fit a monthly rule, and the rule does not use them.
- `efa-euro-rate-easing` (candidate) and `hyg-uk-rate-easing` (rejected) tested the same form of rule on other assets with other rates. This unit tests the form on a currency pair with the US rate, so it is a new family, not a revision.
- No ticker report covers CHFUSD. No paper is the source: the step from the edge to a rule is this thesis's own. This run is unattended, so no paper was searched for it.

## What the dependency graph says

The thesis rests on one edge, from the build of 2020-01-01: IR3TIB01USM156N predicts CHFUSD at a lag of two months with a negative sign. The thesis agrees with the sign. The rule reads the edge as the change of the rate over three monthly values, not one, so that it covers the two-month lag, and so that one month's noise does not move the book.

## The exact rule

- Ticker: CHFUSD. A held pair earns the Swiss three-month rate less the US one each day (the ticker's `rates`). Benchmark: CHFUSD bought and held (the default).
- Rebalance: monthly, on daily bars.
- Signal: `difference(series(fred.IR3TIB01USM156N), lag(series(fred.IR3TIB01USM156N), months)) > $zero`, with `months: 3` and `zero: 0`. Each value is read as it was public then.
- When the signal holds, hold bills. Else hold CHFUSD with the whole book.
- No parameter was tuned. Three months is the first whole span that covers the edge's lag of two, by the same step that `efa-euro-rate-easing` took from a lag of five to six months.

## The result expected, and what refutes it

Expected: a Sharpe ratio above CHFUSD's, with a smaller largest loss, because the rule steps out in 2004 to 2006 and 2022 to 2023, when the Fed raised its rate, and in 2017 to 2018. The rule may lose in 2022 if the franc fell before the monthly rate showed the rise, and in 2011, when the franc rose and then fell when the Swiss National Bank set a floor against the euro, while US rates were flat.

Refuted if the net Sharpe ratio is not above CHFUSD's, or if the largest loss is not smaller, or if the mean excess over CHFUSD after 2020-01-01 is not above zero.
