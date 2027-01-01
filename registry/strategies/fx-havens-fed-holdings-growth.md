# The yen, franc and Canadian dollar while the Fed's Treasury holdings grow

## In brief

- **Claim:** The yen, the franc and the Canadian dollar gain against the US dollar while the Federal Reserve adds to its Treasury holdings.
- **Rule:** At the start of each week, hold JPYUSD, CHFUSD and CADUSD in equal shares while the Fed's Treasury holdings are above their level 13 weeks earlier, else bills.
- **Result:** Sharpe −0.08 against 1/N's −0.26 from 2003 to 2026, with a drawdown of 35% against 43%; rejected.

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

## The result

The test: `scripts/backtest.py fx-havens-fed-holdings-growth`, on daily prices from 2003-03-25 to 2026-12-11 (6,171 periods), with idle cash at the three-month bill rate, each pair's carry, and UK tax. It was run once, with the rule and the parameters of the thesis.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.355 against the level 0.95, over 1 trial, and StepM doesn't reject zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is +0.000001 a period, which is zero.

| Metric | Strategy, net | Buy and hold | 1/N of the three, reset weekly |
| --- | --- | --- | --- |
| A year | +1.2% | +0.8% | −0.3% |
| Volatility | 5.6% | 7.2% | |
| Sharpe ratio | −0.08 | −0.10 | −0.25 |
| Max drawdown | −34.8% | −35.7% | −43.0% |

- Costs: 14% of the Sharpe ratio before costs. Turnover: 0.6% of the book a period.
- Mean gross exposure and time in market: 64%.
- Beta: 0.59 to the benchmark, 0.02 to the market.
- Factors: the alpha after the Fama–French five factors and momentum is −0.5% a year (standard error 1.1%). The factors explain under 1% of its variance.
- Crisis windows: it covers the financial crisis and the Covid crash, but not LTCM and Russia.

**Did the thesis hold? Only in the letter of its test.** The Sharpe ratio is above the benchmark's, as the thesis asked, and the mean excess after the source is above 0. But the whole gain is the bills that the book held while the pairs earned less than bills. In the market, the mean excess over the benchmark is +0.0001% a period, and the in-market Sharpe ratio is −0.01. A random exposure of the same size does as well: the strategy is at the 52nd percentile of that null (p = 0.48). So the gate's timing adds nothing, and the verdict is right to reject it.

**After the source.** In the 2,848 periods after 31 December 2015 the Sharpe ratio is +0.17 against the benchmark's +0.00, with a mean excess of +0.003% a period. Before it, the Sharpe ratio is +0.29 against +0.24, with a mean excess of −0.0001% a period. (These Sharpe ratios are as the record's `out of sample` section gives them, on a different basis from the table's.) Most of the gain after the source is 2024, when the gate was shut and the yen fell.

The spells below come from the recorded daily returns. The years' returns are the strategy's, net, and the benchmark's.

| Spell | Gate | What it did |
| --- | --- | --- |
| 2003 to 2007 | mostly open | the Fed's holdings grew slowly with the currency in circulation, so the gate said nothing about policy; it was shut from late August to December 2007 and missed the yen's gain (+6.1% against +12.1%) |
| 2008 | mostly shut | the Fed sold Treasuries to fund its crisis loans, so the gate missed the yen's rise in the crash (+0.9% against +4.7%) |
| April 2009 to January 2015 | open | the first purchase programmes, but also the Bank of Japan's much larger purchases from 2013: −7.3% in 2013 and −10.1% in 2014, as the yen fell |
| 2016 and 2017 | in and out | reinvestment kept the holdings almost flat, so the gate flipped on small changes (−5.4% against +1.4% in 2016) |
| November 2017 to October 2019 | shut | the runoff; +2.0% against −1.4% in 2018 |
| October 2019 to July 2022 | open | the bill purchases and the pandemic programme; it held the yen through most of its fall in 2021 and 2022 (−5.5% and −7.1%) |
| July 2022 to December 2025 | shut | the second runoff; +5.2% against −6.7% in 2024, but −2.8 points behind in 2025 |

## What it had to do without

- **The other central bank's balance sheet.** The rule reads the Fed alone. From 2013 the Bank of Japan bought far more than the Fed, so the yen fell while the gate was open. A revision could gate each pair on the Fed's holdings growth less that of the pair's own central bank, from FRED's `JPNASSETS` (Bank of Japan) and the SNB's and Bank of Canada's balance sheets. That is a new trial in this family.
- **Announcement dates.** Neely (2015) measures the move at each announcement. The holdings move months later, after the price has adjusted. A dataset of the Fed's purchase announcements is in `wanted`.
- **The paper itself.** Its publisher's page and the working paper's link failed, so the spec gives only its year, and its sample end is not known here.
- **Quotes.** The pairs trade on unregulated interbank venues, as Yahoo quotes them. The harness flags many single-day moves over 4σ in each pair, most of them real, such as the franc's +19% on 15 January 2015.

## Literature issues opened

- Issue #2801, a review of Neely (2015).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.20% | +1.19% |
| Sharpe ratio, net | -0.082 | -0.083 |
| Maximum drawdown | -34.8% | -34.9% |
| Costs, of capital | 6.5% | 6.8% |
| Deflated Sharpe ratio | 0.345 | 0.342 |

The verdict does not change.
