# The yen, franc and Canadian dollar while the Fed's Treasury holdings grow

## The claim

The US dollar falls against other currencies while the Federal Reserve adds to its holdings of Treasury securities, and it rises while the Fed lets them run off. At the start of each ISO week, hold JPYUSD, CHFUSD and CADUSD in equal shares while the holdings are larger than 13 weekly values earlier, and three-month bills otherwise. Its Sharpe ratio is then higher than that of 1/N of the three pairs bought and held.

## The mechanism

When the Fed buys Treasuries, it pays with new reserves and lowers the yields on long US bonds. Foreign and domestic investors who sold the bonds look for yield elsewhere, and some of that money goes abroad. The expected path of US rates also falls against foreign rates. Both lower the dollar's value. When the holdings run off, the public must fund the Treasury in place of the Fed, US term premia rise, and the dollar gains. Purchase and runoff programmes last for months or years, so a weekly check of a slow series can follow them and seldom trades. The losers are the holders of dollars who keep them through a purchase programme.

The three pairs are the draw's suggestions. The yen and the franc are funding currencies, and the Canadian dollar is a commodity currency, so they react to risk in different ways. A long position in each earns the foreign short rate less the US rate. That carry was negative for the yen and the franc for most of the sample.

The case against it is strong. The Fed announces each programme before it starts, so the exchange rate moves at the announcement, months before the holdings move. Purchases to keep reserves ample, as from October 2019, add to the holdings with no change in the stance of policy. And the holdings grew fastest in March 2020, when the dollar first rose in a rush for cash.

## The sources

- Neely, C. J. (2015). Unconventional monetary policy had large international effects. *Journal of Banking & Finance* 52, 101–111, doi:10.1016/j.jbankfin.2014.11.019. Crossref gives its issue as March 2015 and lists no retraction or correction. It is an event study of the Fed's large-scale asset purchase announcements of 2008 and 2009, and it finds that they lowered the dollar's value against the currencies it studies. I could not read the paper itself (the publisher's page and the working paper's link both failed), so the spec gives only the year of publication, 2015, which counts as its 31 December. That is later than the true date, so the split errs on the side of more data before it. The paper doesn't test this rule, and it measures announcements, not the holdings.
- `crypto-fed-holdings-growth` gates BTC-USD and ETH-USD on the same series with the same 13-week window and zero threshold. `chf-us-rate-easing` holds the franc while the US short rate falls, and `fx-dollar-funding` gates the dollar on funding conditions. No unit yet gates currency pairs on the Fed's balance sheet.

## What the dependency graph says

No report in `docs/tickers/` covers JPYUSD, CHFUSD or CADUSD. The draw's edges from the build as of 2020-01-01 into these pairs come from gold (MGC=F to JPYUSD=X, lag 2, sign +), Altria (MO to JPYUSD=X), the US three-month interbank rate (to CHFUSD=X, lag 2 months, sign −), and the pairs' own other quotes (USDCHF=X and DEXSZUS to CHFUSD=X; DEXJPUS to JPYUSD=X). None of them comes from the Fed's holdings. This rule uses no edge. The rate edge agrees with its mechanism in sign: a lower US rate leads to a stronger franc.

## The exact rule

- Tickers: JPYUSD, CHFUSD and CADUSD, on daily bars from Yahoo Finance. Each earns its short-rate gap as carry (#1081).
- Horizon: weekly. The rule acts on the first bar of each ISO week.
- Data: FRED's `TREAST`, the Wednesday level of the Fed's Treasury holdings in the H.4.1 release, as known then through ALFRED's vintages.
- Signal: hold the three pairs while `return(series(fred.TREAST), weeks) > $zero`, with `weeks: 13`, one quarter, and `zero: 0`.
- Sizing: equal weights, long only. When the gate is shut, the whole book is in bills.
- Benchmark: the default, 1/N of the three pairs held long.

The quarter's window and the zero threshold are copied from `crypto-fed-holdings-growth`, with no search. The broad dates of the Fed's programmes and of the dollar's large moves are public knowledge, and I knew them when I wrote this. So the thesis isn't free of hindsight.

## The result expected, and what refutes it

Expected: a Sharpe ratio above the benchmark's, with the gate open from 2009 to 2014 and from late 2019 to early 2022, and shut through 2018 and from mid-2022, when the dollar was strong.

Refuted if the Sharpe ratio is at or below the benchmark's. A mean excess over the benchmark at or below 0 after the source's publication also counts against it.
