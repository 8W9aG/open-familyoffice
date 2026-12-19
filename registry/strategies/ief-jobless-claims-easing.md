# Intermediate Treasuries while jobless claims rise and the 2-year yield falls

## The claim

Rising jobless claims predict that intermediate Treasuries beat bills over the next week only when the market does not expect the Federal Reserve to tighten. So hold IEF, the iShares 7-10 year Treasury ETF, at the start of each week when two conditions are both true:

1. The mean of the last 4 weekly initial claims (FRED's ICSA, as known then) is above the mean of the last 26, as in `ief-jobless-claims-trend`.
2. The 2-year Treasury yield (FRED's DGS2, as known then) is below its mean over the last 126 business days, about 26 weeks.

Otherwise hold three-month bills. The rule earns more per unit of risk than IEF bought and held, after costs.

This is a revision of `ief-jobless-claims-trend`, a new trial in its family.

## What failed in the unit it revises

`ief-jobless-claims-trend` was rejected: a net Sharpe ratio of +0.06 against IEF's +0.19 from 2002 to 2026, with a mean excess over IEF below 0 before and after its source. Its write-up gives the main cause. In spring 2022 claims rose from a record low while the Federal Reserve raised rates, so the rule held IEF in part of its worst year. Claims are one weak input to the expected path of the policy rate, and the rule read them with no regard for that path. A rise in claims is news that should lower that path, but it does not lower yields when the Federal Reserve is tightening against inflation.

The revision adds the market's own reading of the policy path, the 2-year yield. It keeps the claims signal and its two windows unchanged, so that the one change is the filter.

## The mechanism

The 2-year yield is about the mean policy rate that the market expects over two years. When it is below its 26-week mean, the market has moved to expect a lower policy path. Then news of a weaker labour market, a rise in claims, adds to a move that the Federal Reserve is free to make, and the longer yields that IEF holds should fall too. When the 2-year yield rises, the Federal Reserve is tightening or is expected to, as in 2022. Then the rise in claims does not stop yields from rising, and bills lose less than IEF. The ones who lose are holders who stay out of intermediate Treasuries while a weaker labour market and an easing policy path agree.

The filter is not a test of bond momentum by itself: the rule holds IEF only when claims also trend up, and claims are an input that the price of IEF does not contain.

## The sources

- Ludvigson and Ng (2009), "Macro factors in bond risk premia", Review of Financial Studies 22(12), 5027–5067, December 2009 (NBER Working Paper 11703, October 2005). As in `ief-jobless-claims-trend`, the thesis rests on it only for the claim that real-activity data predict bond returns. Its sample end was not stated on the pages that could be read, so it gets none. The split for the after-source check is at its publication year, 2009. Literature issue 1704 covers it.
- Brooks (2017), "A half century of macro momentum" (AQR), through `ief-macro-momentum`: its monetary-policy theme reads a falling 2-year yield as a signal for bonds. This thesis uses the same direction of the 2-year yield, but as a condition on the claims signal, not as one of four votes. No page in `docs/literature/` covers Brooks (2017). This run is unattended, so it does not read the source again.

## What the dependency graph says

`docs/tickers/` has no report for IEF, ICSA or DGS2, and the graph's committed summary (`registry/graphs/all.json`) holds only counts of edges. The rule uses no edge of the graph, so the spec names no `edges`.

## The exact rule

- Ticker traded: IEF. Benchmark: IEF bought and held (`benchmark: IEF`), as in the unit it revises.
- Series read: FRED's ICSA (weekly, seasonally adjusted) and DGS2 (daily), each read as known at each bar from its ALFRED vintages.
- Horizon: weekly, on IEF's daily bars.
- Signal: hold while `mean(series(fred.ICSA), short) > mean(series(fred.ICSA), long) and series(fred.DGS2) < mean(series(fred.DGS2), days)`, with `short: 4`, `long: 26` (weekly values, unchanged from the unit it revises) and `days: 126` (daily values, about 26 weeks, chosen to match the long claims window). None of the three was searched.
- Sizing: the whole book long IEF while the signal holds, else bills.
- Family: `ief-jobless-claims-trend`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above IEF's and above the +0.06 of `ief-jobless-claims-trend`, with a smaller drawdown than IEF's. The filter should take the rule out of IEF in 2022 and in other spans of rising rates, and keep it in IEF in 2008 and early 2020, when claims rose and the 2-year yield fell. It will hold IEF less of the time than the 35% of the unit it revises, so it may still miss most of IEF's gains in years when claims fall and yields fall.

Refuted if the net Sharpe ratio over IEF's span is at or below IEF's, or the deflated Sharpe ratio, counted over the two trials of the family, is below the harness's level, or the mean excess over IEF after 2009 isn't above 0.
