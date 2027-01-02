# Treasury curve carry with two daily equity rules, under hierarchical risk parity

Draw `draw-1216110233`: an explore draw for a daily portfolio in the bonds market. This thesis was written before any test.

The draw suggested `pead-sp100-sue`, `treasury-curve-carry` and `us-intl-dual-momentum-daily`, with `hrp` weighting. This portfolio holds exactly those three, with exactly that weighting. No registered portfolio holds `treasury-curve-carry` or `us-intl-dual-momentum-daily` yet, so the book is new.

- `treasury-curve-carry` (IEF and TLT, monthly) is the bond sleeve. It holds IEF and TLT in equal shares while the 10-year Treasury yield is above the 3-month bill rate, and bills otherwise.
- `us-intl-dual-momentum-daily` (IVV and EFA, daily) holds the better of IVV and EFA over 252 days while IVV's 252-day return is above 0, and bills otherwise.
- `pead-sp100-sue` (S&P 100 stocks, daily) holds the top 10 S&P 100 members by positive standardised unexpected earnings.

The portfolio's horizon is the finest of its members' horizons (`schedule.finest`), so it is daily.

## In brief

- **Claim:** A Treasury duration sleeve hedges two daily equity sleeves, so under HRP the book beats each member's Sharpe ratio over cash.
- **Rule:** Hold `treasury-curve-carry`, `us-intl-dual-momentum-daily` and `pead-sp100-sue`, weighted by hierarchical risk parity over 63 daily bars.
- **Result:** Sharpe +0.34 against buy-and-hold's +0.70 from 1962 to 2026, with a drawdown of 37% against 51%, and a DSR of 0.997; candidate.

## The claim

One Treasury duration sleeve and two daily equity sleeves, weighted by hierarchical risk parity over each sleeve's last 63 daily bars, give one book whose Sharpe ratio over cash is higher than each member's alone in the same run.

## The mechanism

- **The bond sleeve is a hedge for the equity sleeves.** Since about 2000, the returns of US Treasury bonds have had a negative covariance with stock returns. Campbell, Sunderam and Viceira (2017, `docs/literature/campbell-sunderam-viceira-bonds.md`) show the 10-year Treasury's CAPM beta near −0.2 from 2000 to 2015, after about +0.4 from 1980 to 2000. So a duration sleeve tends to gain when the equity sleeves lose.
- **HRP gives the bond sleeve a large share.** HRP splits the sleeves into clusters by correlation distance, and gives each half of a split weight in inverse proportion to its variance (López de Prado 2016, `docs/literature/hierarchical-risk-parity.md`). The two equity sleeves should form one cluster and the bond sleeve the other. The bond sleeve's variance is lower than that of the equity cluster, so it should take more than half the book on most days.
- **Each sleeve has its own source of return.** The bond sleeve earns the term premium while the curve slopes up (Fama and Bliss 1987; Koijen, Moskowitz, Pedersen and Vrugt 2018). Dual momentum earns the equity premium and leaves equities in long falls (Antonacci 2014). PEAD earns the drift after earnings surprises (Bernard and Thomas 1989).

With returns of low or negative correlation, the book's volatility is lower than the weighted mean of its sleeves' volatilities. If each sleeve has a positive excess return over cash, the book's Sharpe ratio over cash can be higher than each sleeve's alone.

Who loses: the counterparties of each member's edge, if it has one. These are holders of bills who don't take the term premium, investors who hold equities through long falls, and investors who react slowly to earnings news. The portfolio adds no edge of its own. It spreads the risk.

## The sources

- López de Prado (2016), for the weighting. Reviewed in `docs/literature/hierarchical-risk-parity.md`.
- Campbell, Sunderam and Viceira (2017), for the negative stock–bond covariance after 2000. Reviewed in `docs/literature/campbell-sunderam-viceira-bonds.md`.
- The members' sources, as their write-ups give them.

The spec has no `source`. The portfolio rests on the general argument for combining sleeves with low correlation, not on a dated rule from one source. So the backtest has no split at a source's date.

**A selection to declare.** The draw chose the three members, not I. But I know their results: `pead-sp100-sue` is a candidate (Sharpe +0.68 from 2011), `us-intl-dual-momentum-daily` is a candidate (Sharpe +0.51 from 2001), and `treasury-curve-carry` is rejected (Sharpe +0.24 from 2002). So this test is not out of sample.

## The dependency graph

No member's rule rests on an edge from the dependency graph, and this portfolio adds none. The registry has no research report (`docs/tickers/<TICKER>.md`) for IEF, TLT, IVV or EFA, so there is no section 4 to read. The thesis uses no edge.

## The exact rule

- Holdings: `treasury-curve-carry`, `us-intl-dual-momentum-daily` and `pead-sp100-sue`, each with the parameters of its registered spec.
- Weighting: `hrp` over each sleeve's last 63 daily book returns (one quarter), the window of `equities-daily-four-rules-hrp`. I chose it before any test, and I try no other window.
- A sleeve in bills has a spread of 0, so it gets weight 0, and the other sleeves share the book. `pead-sp100-sue` has no earnings data before 2011, so before then the book holds only the other two.
- Horizon: daily, the finest of the members' horizons.
- Venue, tax and benchmarks: as the harness sets them for a portfolio. These are Interactive Brokers US stocks, the UK tax regime, `DTB3` for cash, buy-and-hold of the tickers, and each strategy alone.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash above that of `us-intl-dual-momentum-daily` and `pead-sp100-sue` alone in the same run, with a maximum drawdown well below each equity sleeve's. The bond sleeve should hold more than half the book on most days.

The risk: `treasury-curve-carry` has a low Sharpe ratio, and 2022 was a year when stocks and bonds fell together. HRP gives that weak sleeve the largest share, and this can pull the book's excess return down more than the hedge lowers its volatility. The curve was inverted for much of 2022 to 2024, so the bond sleeve was mostly in bills then. That limits its loss, but it also removes the hedge.

Refuted if the portfolio's Sharpe ratio over cash is not higher than that of each member alone in the same run.

## The result

The test: `uv run python scripts/backtest_portfolios.py --pull --only bonds-daily-curve-carry-two-equity-rules-hrp`, which runs `portfolios.evaluate_portfolio` and writes `backtests/portfolios/bonds-daily-curve-carry-two-equity-rules-hrp.json`. The data is Yahoo Finance daily bars of IEF, TLT, IVV, EFA and the S&P 100 members, SEC XBRL quarterly earnings and 8-K release dates, and FRED `DGS10` and `DTB3`. The run goes from 1962-01-03 to 2026-12-15 (16,347 daily periods), because the oldest S&P 100 member's prices start in 1962. The book holds only bills until `us-intl-dual-momentum-daily` first holds stocks on 2002-04-01. `treasury-curve-carry` starts on 2002-08-02, and `pead-sp100-sue` on 2011-11-08. Idle cash earns `DTB3`. Fills pay Interactive Brokers US stock costs and the quoted spreads, under the UK tax regime. The harness's benchmark is buy-and-hold of the tickers.

**Verdict label: candidate.** The look-ahead oracle, the **deflated Sharpe ratio** (**DSR 0.995** against 0.95, over 1 trial), **StepM** (it rejects zero alpha at a family-wise error of 10%), the maximum drawdown (26.5%, under the cap of 50%) and position (37.3% mean gross exposure over the whole run) passed. **Excess after costs and tax** failed: its Sharpe ratio over bills is below the benchmark's by 0.030 a period, and the mean excess over the benchmark is **−0.000384** a period. The pool-candidate check failed (null p = 1.000). Warnings: survivorship (#231, #1058), because only 89 of the S&P 100's members have prices on 2008-12-03; and a lower tail exponent of 1.88 ± 0.07 (#455). Costs take only 3% of the Sharpe ratio before costs. The run covers LTCM and Russia, the financial crisis and the Covid crash (#557).

The record's whole-run figures put 40 years of bills before 2002 into every row. So the table below starts on 2002-08-02, the first day that all three sleeves except `pead-sp100-sue` can trade. I computed it from the record's daily series: the portfolio's net returns, each member's returns alone on the same days, the benchmark and the bill rate. The Sharpe ratios are annualised with √252.

| Net, 2002-08-02 to 2026-12-15 | Total | A year | Volatility | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- |
| **`bonds-daily-curve-carry-two-equity-rules-hrp`** | **+348.8%** | **+6.4%** | **9.4%** | **+0.51** | **−26.5%** |
| `treasury-curve-carry` alone | +145.0% | +3.8% | 9.3% | +0.25 | −34.4% |
| `us-intl-dual-momentum-daily` alone | +555.8% | +8.0% | 13.8% | +0.50 | −25.9% |
| `pead-sp100-sue` alone (bills before 2011-11-08) | +648.6% | +8.6% | 14.5% | +0.52 | −33.1% |
| Buy-and-hold of the tickers | +3,369.5% | +15.7% | 19.1% | +0.77 | −50.8% |
| Cash (`DTB3`) | +54.0% | +1.8% | — | — | 0.0% |

From 2011-11-08, when all three sleeves trade:

| Net, 2011-11-08 to 2026-12-15 | Total | A year | Volatility | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- |
| **`bonds-daily-curve-carry-two-equity-rules-hrp`** | **+97.1%** | **+4.6%** | **9.3%** | **+0.35** | **−26.5%** |
| `treasury-curve-carry` alone | +26.7% | +1.6% | 8.5% | +0.02 | −34.4% |
| `us-intl-dual-momentum-daily` alone | +206.6% | +7.7% | 13.4% | +0.49 | −25.9% |
| `pead-sp100-sue` alone | +530.3% | +13.0% | 18.5% | +0.66 | −33.1% |
| Buy-and-hold of the tickers | +1,010.7% | +17.3% | 17.4% | +0.91 | −35.6% |

**The thesis did not hold.** The portfolio's Sharpe ratio over cash is not above each member's alone. From 2002 it is +0.51, level with `us-intl-dual-momentum-daily` (+0.50) and `pead-sp100-sue` (+0.52). From 2011, when all three sleeves trade, it is +0.35, below both equity sleeves (+0.49 and +0.66).

What held and what failed:

- **The hedge was real.** From 2002, the bond sleeve's daily excess returns have a correlation of −0.21 with `us-intl-dual-momentum-daily` and −0.13 with `pead-sp100-sue`. The two equity sleeves have a correlation of +0.52. So HRP found the two clusters that the thesis expected, and the book's volatility (9.4%) is close to the bond sleeve's alone, not the equity sleeves'.
- **HRP gave the weak sleeve the most weight.** The bond sleeve had the largest mean weight (0.45, against 0.29 and 0.26), but its Sharpe ratio over cash from 2011 is only +0.02. Inverse-variance weights do not read a sleeve's return. So the lower volatility did not make up for the excess return lost to the bond sleeve, as the thesis's risk said.
- **2022 removed the hedge.** In 2022 the book lost 21.7%: `treasury-curve-carry` lost 20.2%, `us-intl-dual-momentum-daily` 16.6% and `pead-sp100-sue` 18.8%. The curve stayed upward-sloping until late 2022, so the bond sleeve held IEF and TLT through most of the year's fall in bond prices. Stocks and bonds fell together, and that is the positive stock–bond covariance that Campbell, Sunderam and Viceira (2017) found before 2000.
- **The label is `candidate` but not because of the claim.** The DSR, StepM and the drawdown cap pass because the book has a low volatility and a long, mostly positive record over bills. It doesn't beat buy-and-hold of its tickers, so `excess after costs and tax` fails.

## What the portfolio had to do without

- **Bond history before 2002.** IEF and TLT start in 2002, so the bond sleeve can't trade before then. The book can't be tested in the 1980s and 1990s, when stocks and bonds moved together. That is the period that would test the hedge most.
- **Earnings before 2011.** `pead-sp100-sue` first holds stocks in November 2011 in this run, so the earnings sleeve has 15 years. Before then, the book has only two sleeves.
- **Survivorship.** The S&P 100 universe misses some delisted members (89 of about 100 on 2008-12-03), so `pead-sp100-sue` can be biased upward.

The `wanted` entry in the spec records the Gürkaynak–Sack–Wright curve, which would give the bond sleeve its history back to 1961.

## Literature

The thesis cites two sources outside the members' own: López de Prado (2016) and Campbell, Sunderam and Viceira (2017). Both have pages in `docs/literature/`, so this draw opens no literature issue. The members' sources are covered by their own write-ups.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.32 to +0.34, the maximum drawdown from 26% to 36%, and the turnover from 1.64% to 1.37% a period. The verdict stays "candidate". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Note, 2026-12-30: rerun on the corrected SEC filings (#4857)

#4659 corrected how the SEC filings are read and reran `pead-sp100-sue`, but not this portfolio. This run is as of the same time as the earlier record. The sleeve now agrees with the strategy's own record on all but 2 of their 3,797 shared days. Both days are in 2011, and they differed before too. It differs from the earlier sleeve on 991 days, from 2016 to 2026. The other members' returns alone don't change, and no check changes its result.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +6.31% | +6.40% |
| Sharpe ratio, net | +0.334 | +0.349 |
| Maximum drawdown | -36.3% | -35.7% |
| Deflated Sharpe ratio | 0.997 | 0.998 |

## Note, 2026-12-30: rerun after a fix to the dates of the earnings surprises (#4916)

The member `pead-sp100-sue` read some earnings surprises from the quarter before the one that a release reports. #4916 fixed that and reran the strategy. This run is as of the same time as the earlier record, on the same data. With the old pairing, the same run gives the earlier record's returns. So the fix alone changes the return on 1,562 of 16,347 shared periods. Only this sleeve's returns change. The thesis still fails, because the book is still not above each member alone.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +6.40% | +6.42% |
| Sharpe ratio, net | +0.349 | +0.353 |
| Maximum drawdown | −35.7% | −35.9% |
| Deflated Sharpe ratio | 0.998 | 0.998 |

## Note, 2027-01-02: rerun with the older earnings releases (#2762)

The member `pead-sp100-sue` now reads each earnings release since 2004. Before, it read only those in EDGAR's list of recent filings. This run is as of the same time as the earlier record, on the same data apart from the releases. Only this sleeve's returns change, and the other members' returns are the same on every period. So the older releases change the book's return on 3,385 of 16,347 shared periods. No check changes its result.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Periods | 16,347 | 16,347 |
| Return a year, net | +6.42% | +6.37% |
| Sharpe ratio, net | +0.353 | +0.336 |
| Sharpe ratio, buy and hold | +0.697 | +0.697 |
| Maximum drawdown | −35.9% | −37.5% |
| Deflated Sharpe ratio | 0.998 | 0.997 |

The book loses a little, as its sleeve does. Its Sharpe ratio is still below that of `pead-sp100-sue` alone in the same run (+0.368). So the thesis still fails.

## Note, 2027-01-03: rerun with each surprise as it was first known (#5189)

The member `pead-sp100-sue` now uses each quarter's EPS as it was known at each earnings surprise. Before, a later restatement could move or change an older surprise. This run is as of the same time as the earlier record, on the same data. Only this sleeve's returns change, and the other members' returns are the same on every period. So the fix changes the book's return on 132 of 16,347 days by more than 0.001%. No check changes its result.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Periods | 16,347 | 16,347 |
| Return a year, net | +6.37% | +6.38% |
| Sharpe ratio, net | +0.336 | +0.337 |
| Sharpe ratio, buy and hold | +0.697 | +0.697 |
| Maximum drawdown | −37.5% | −37.5% |
| Deflated Sharpe ratio | 0.997 | 0.997 |

The book changes little. Its Sharpe ratio is still far below buy-and-hold's (+0.697). So the thesis still fails.
