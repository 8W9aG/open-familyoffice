# Four daily equity rules, under hierarchical risk parity

Draw `draw-1203113958`: an explore draw for a daily portfolio in the equities market. This thesis was written before any test.

The draw suggested `football-away-favourites`, `football-cod-overreaction-deciles` and `spy-intraday-momentum-confirm-timed`, with `hrp` weighting. None of the three trades equities at the daily horizon: the two football rules bet on football matches, and the SPY rule is hourly. So this portfolio keeps the suggested weighting and holds the registry's daily equities rules. There are four families of them, and the portfolio holds one member of each:

- `equity-turn-of-month` (SPY), which is alone in its family.
- `fomc-cycle-even-weeks` (SPY), the latest member added to the `pre-fomc-drift` family.
- `pead-sp100-sue` (the S&P 100), which is alone in its family.
- `vnq-real-yield` (VNQ), which is alone in its family.

As in `equities-hourly-clock-hrp`, the `pre-fomc-drift` member is the family's latest revision, not the one with the best result. Choosing a member by its result would be a selection that the trial count doesn't see.

## In brief

- **Claim:** Four daily equity rules give one book a higher Sharpe ratio over cash than its best member.
- **Rule:** Hold `equity-turn-of-month`, `fomc-cycle-even-weeks`, `pead-sp100-sue` and `vnq-real-yield`, weighted by hierarchical risk parity over 63 daily bars.
- **Result:** Sharpe +0.30 against buy-and-hold's +0.69 from 1962 to 2026, with a drawdown of 42% against 52%, and a DSR of 0.993; candidate.

## The claim

Four daily equity rules give one book whose Sharpe ratio over cash is higher than the best member's alone in the same run.

## The mechanism

Each rule holds equities for only part of the time, and holds bills for the rest:

- `equity-turn-of-month` holds SPY on the last trading day of each month and the first three of the next (about 18% of days).
- `fomc-cycle-even-weeks` holds SPY in weeks 0, 2, 4 and 6 of the FOMC cycle, counted from the day before each scheduled meeting (about half of the days).
- `pead-sp100-sue` holds in equal shares the top 10 S&P 100 members by positive standardised unexpected earnings, when there are any (about 22% mean gross exposure).
- `vnq-real-yield` holds VNQ while the 10-year TIPS yield is below its level 20 days before (about half of the days).

So the four rules are often in the market on different days, and they hold different things on the days that they overlap: SPY, single stocks after their earnings, and REITs.

The portfolio harness reads each sleeve's spread from its holdings now, applied to the trailing window of closes (`portfolios.weights`). A sleeve that holds only bills now has spread 0, so it gets weight 0. `commodities-hourly-minvar`, `futures-hourly-clock-hrp` and `equities-hourly-clock-hrp` found that this makes a windowed weighting act as a clock. Here, on a day when only one rule holds equities, the whole book goes to it. On a day when two or more hold, HRP splits the book between them by the inverse of each cluster's variance over the last 63 daily bars (a quarter). The two SPY rules hold the same asset, so their correlation is near 1 on the days that both hold. HRP puts them in one cluster, and the cluster shares the book with PEAD and VNQ.

Who loses: the counterparties of each member's edge, if it has one. The turn-of-month effect comes from investors whose cash arrives at the month's end (Lakonishok and Smidt 1988; McConnell and Xu 2008). The FOMC-cycle premium comes from investors who bear the risk of news from the Fed in the even weeks (Cieslak, Morse and Vissing-Jorgensen 2019). The earnings drift comes from investors who react too little to an earnings surprise (Bernard and Thomas 1989). The real-yield rule takes from REIT holders who don't sell when real yields rise (Banati, van Hofwegen, Wander and Tremblay 2015). This portfolio adds no edge. It holds each edge for more of the book's capital, and on the days that rules overlap, it spreads the risk.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: "Building Diversified Portfolios that Outperform Out-of-Sample", *The Journal of Portfolio Management* 42(4). Its tests are on simulated returns, so it states no sample end. It was published in 2016, before most of the data. The spec has no `source`, so the backtest has no split at a source's date.
- The members' sources, as their write-ups give them.

**A selection to declare.** These are the only four families in the registry that trade equities at the daily horizon, so I did not choose them from a larger set. But I know their results: `fomc-cycle-even-weeks` and `pead-sp100-sue` are `candidate`, with Sharpe ratios of +0.53; `equity-turn-of-month` and `vnq-real-yield` are `rejected`, with +0.28 and −0.14. So this test is not out of sample.

## The exact rule

- Holdings: `equity-turn-of-month`, `fomc-cycle-even-weeks`, `pead-sp100-sue` and `vnq-real-yield`, each with the parameters of its registered spec.
- Weighting: `hrp` over each sleeve's last 63 daily bars (`window: 63`). A sleeve in bills gets weight 0. When no sleeve has a positive spread, the weights fall back to equal.
- Horizon: `daily`, the horizon of the four holdings.
- Venue, tax and benchmarks: as the harness sets them for a portfolio: Interactive Brokers US stocks, the UK tax regime, `DTB3` for cash, buy-and-hold of the tickers, and each strategy alone.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash a little above the best member's, near +0.6, with a maximum drawdown smaller than SPY's. The book is in equities on more days than any one member is, so its volatility should be between that of the members and that of SPY.

The risk is the clock. On a day when only `vnq-real-yield` holds, the whole book is in VNQ, and that rule lost money over cash. On a day when only `pead-sp100-sue` holds, the whole book holds ten stocks, and that rule's costs took 73% of its gross Sharpe ratio. With the whole book in it, the costs can be larger, not smaller.

Refuted if the portfolio's Sharpe ratio over cash is not higher than that of each member alone in the same run.

## The result

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still rejected.** From 2013 on, each stock that its S&P 100 strategies trade pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). The Sharpe ratio is +0.20, against +0.06, and the return a year is 6.5%, against 4.5%. Buy-and-hold has a Sharpe ratio of +0.50. The DSR is 0.948 over 1 trial, against 0.685. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

The test: `scripts/backtest_portfolios.py`'s steps for this one portfolio (`portfolios.evaluate_portfolio`, then the record in `backtests/portfolios/equities-daily-four-rules-hrp.json`), as in `futures-monthly-trend-sides-equal`. The data is Yahoo Finance daily bars of SPY, VNQ and the S&P 100 members, SEC XBRL quarterly earnings, FRED `DFII10` and `DTB3`. The run goes from 1962-01-03 to 2026-12-02 (16,338 daily periods), because the oldest S&P 100 member's prices start in 1962. Every sleeve holds only bills until SPY starts on 1993-01-29. `vnq-real-yield` starts in 2004, and `pead-sp100-sue` holds no stock before 2016. Idle cash earns `DTB3`. Fills pay the harness's default costs (`ibkr-us-stocks`) and the estimated spreads, under the UK tax regime. The harness's benchmark is buy-and-hold of the tickers.

**Verdict label: rejected.** The look-ahead oracle and position (41.4% mean gross exposure over the whole run) passed. The **deflated Sharpe ratio** failed (**DSR 0.752** against 0.95, over 1 trial). **StepM** does not reject zero alpha at a family-wise error of 10%. **Excess after costs and tax** failed: the mean excess over the benchmark is **−0.000291** a period. Warnings: `trading speed` failed, because costs take **96%** of the Sharpe ratio before costs; survivorship (#231, #1058), because only 79 of the S&P 100's members have prices on 2008-12-03; and a lower tail exponent of 1.84 ± 0.06 (#455). The run covers LTCM and Russia, the financial crisis and the Covid crash (#557).

The record's whole-run figures put 31 years of bills before 1993 into every row, so the table below starts on 1993-02-01, the first day that a sleeve can hold SPY. I computed it from the record's daily series: the portfolio's net returns, each member's returns alone on the same days, the benchmark and the bill rate. The Sharpe ratios are annualised with √252.

| Net, 1993-02-01 to 2026-12-02 | Total | A year | Volatility | Raw Sharpe | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| **`equities-daily-four-rules-hrp`** | **+174.7%** | **+3.0%** | **18.5%** | **+0.25** | **+0.12** | **−58.2%** |
| `equity-turn-of-month` alone | +340.7% | +4.5% | 7.7% | +0.61 | +0.28 | −17.2% |
| `fomc-cycle-even-weeks` alone | +1,794.9% | +9.1% | 13.6% | +0.71 | +0.52 | −32.0% |
| `pead-sp100-sue` alone | +536.0% | +5.6% | 11.5% | +0.53 | +0.31 | −27.3% |
| `vnq-real-yield` alone | −22.0% | −0.7% | 16.6% | +0.04 | −0.11 | −67.3% |
| Buy-and-hold of the tickers | +3,354.5% | +11.0% | 16.7% | +0.71 | +0.56 | −44.5% |
| Cash (`DTB3`) | +135.9% | +2.6% | — | — | — | 0.0% |

By calendar year, from 1993:

| Year | Portfolio | Turn of month | FOMC even weeks | PEAD | VNQ real yield | Buy-and-hold | Cash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1993 | −1.4% | −0.4% | +3.1% | +3.1% | +3.1% | −5.3% | +3.1% |
| 1994 | +0.5% | −1.8% | +2.6% | +4.4% | +4.4% | +11.0% | +4.4% |
| 1995 | +18.6% | +14.2% | +11.2% | +5.7% | +5.7% | +50.8% | +5.7% |
| 1996 | +13.0% | +10.9% | +11.2% | +5.2% | +5.2% | +27.3% | +5.2% |
| 1997 | +25.6% | +21.1% | +16.9% | +5.3% | +5.3% | +28.0% | +5.3% |
| 1998 | +38.2% | −7.9% | +55.1% | +5.0% | +5.0% | +14.8% | +5.0% |
| 1999 | +14.4% | +10.7% | +13.1% | +4.8% | +4.8% | −10.2% | +4.8% |
| 2000 | +0.8% | +7.2% | −6.1% | +6.1% | +6.1% | +20.6% | +6.1% |
| 2001 | +0.7% | +9.9% | +2.1% | +3.6% | +3.6% | −10.5% | +3.6% |
| 2002 | −14.2% | −11.5% | −10.6% | +1.6% | +1.6% | −9.7% | +1.6% |
| 2003 | +34.4% | +14.9% | +32.6% | +1.0% | +1.0% | +22.9% | +1.0% |
| 2004 | +4.0% | +8.2% | +0.4% | +1.4% | +10.9% | +11.8% | +1.4% |
| 2005 | +11.4% | +6.0% | +8.6% | +3.2% | +5.0% | +12.0% | +3.2% |
| 2006 | +16.2% | +5.2% | +1.7% | +4.9% | +18.1% | +24.1% | +4.9% |
| 2007 | −13.2% | +3.9% | +2.2% | +4.6% | −21.3% | +14.7% | +4.6% |
| 2008 | −22.8% | −4.4% | +8.3% | +1.5% | +5.8% | −31.7% | +1.5% |
| 2009 | +0.8% | +1.1% | +22.2% | +0.2% | −23.2% | +26.1% | +0.2% |
| 2010 | +5.4% | +17.0% | +20.0% | +0.1% | −8.9% | +17.8% | +0.1% |
| 2011 | −19.0% | −2.8% | +19.4% | +0.1% | −21.2% | +13.7% | +0.1% |
| 2012 | +2.6% | +5.0% | +12.3% | +0.1% | +8.0% | +10.2% | +0.1% |
| 2013 | +8.8% | +3.3% | +12.2% | +0.1% | −6.8% | +33.0% | +0.1% |
| 2014 | +12.0% | −0.8% | +2.1% | +0.0% | +21.5% | +23.3% | +0.0% |
| 2015 | +6.4% | −0.8% | +14.3% | +0.1% | −2.0% | +11.6% | +0.1% |
| 2016 | +7.7% | +0.5% | +16.0% | +6.5% | −4.0% | +16.3% | +0.3% |
| 2017 | +8.8% | +5.4% | +11.4% | +23.3% | −5.1% | +13.9% | +0.9% |
| 2018 | −12.1% | −1.6% | −13.7% | −4.4% | −11.8% | −15.5% | +2.0% |
| 2019 | +21.7% | +0.4% | +12.3% | +50.5% | +26.6% | +13.4% | +2.1% |
| 2020 | −1.2% | +16.5% | −11.8% | +16.6% | −29.4% | −4.3% | +0.4% |
| 2021 | +10.4% | +1.0% | +6.5% | +29.8% | +13.2% | +13.4% | +0.0% |
| 2022 | −28.0% | −0.4% | −1.5% | −20.1% | −11.7% | +1.7% | +2.0% |
| 2023 | +2.8% | +13.0% | +25.0% | +13.0% | +16.0% | −0.5% | +5.2% |
| 2024 | +6.3% | −0.8% | +14.4% | +20.5% | −9.4% | +19.0% | +5.2% |
| 2025 | −7.0% | +2.6% | +4.6% | +10.4% | −9.5% | +18.1% | +4.2% |
| 2026 (to 2 December) | −13.8% | +16.2% | +13.7% | +1.4% | −3.1% | +30.8% | +3.6% |

The members' daily net returns over the whole run have correlations from +0.15 to +0.35. The record's mean weights are 0.20 for the turn of the month, 0.34 for the FOMC even weeks, 0.22 for PEAD and 0.24 for VNQ.

**Did the thesis hold? No.** Its refutation was that the portfolio's Sharpe ratio over cash is not higher than that of each member alone in the same run. From 1993, it is +0.12, below `fomc-cycle-even-weeks` (+0.52), `pead-sp100-sue` (+0.31) and `equity-turn-of-month` (+0.28). It is above only `vnq-real-yield` (−0.11). Over the whole run, the record gives +0.08. The other expectations failed too: the volatility (18.5%) is higher than every member's and higher than buy-and-hold's (16.7%), and the drawdown (−58.2%) is larger than buy-and-hold's (−44.5%).

The risk that the thesis named, the clock, is what happened. The members have low correlations, but that doesn't help, because a sleeve in bills gets weight 0, and the weights sum to 1. So on a day when only one sleeve holds, the book holds that sleeve at the size of the whole book. Each member alone is in bills for much of the time, so its volatility is low. The book puts the whole book in each sleeve that holds alone, so it takes each sleeve's risk at a larger size, not a smaller one. The record doesn't keep the weights of each day, so I can't say on which days each sleeve held alone. The years show the result:

- In 2007 and 2011, the book lost 13.2% and 19.0%. Only `vnq-real-yield` lost more (21.3% and 21.2%); each of the other three members gained, or lost less than 5%.
- In 2022, the book lost 28.0%, more than every member. The worst member, `pead-sp100-sue`, lost 20.1%.
- In 2026, three members gained (+16.2%, +13.7% and +1.4%) and the book lost 13.8%.
- Costs take 96% of the gross Sharpe ratio. Each time a sleeve goes into or out of the market, the weights of every other sleeve change, so the book trades on days when no member's own holdings change.

There is no `source` in the spec, so the harness has no `after the source` check.

## What it did without

- **A weighting that keeps a sleeve's own cash.** The harness's windowed weightings give a sleeve in bills weight 0 (`portfolios.weights`). A weighting that read each sleeve's volatility over the window, with its days in bills, would leave the cash in place. Then a sleeve that holds alone would get only its own share. Fixed weights do this, as in `commodities-daily-trend-vix-equal`.
- **An out-of-sample choice of sleeves.** These are the only four daily equities families, but I knew their results before I wrote the thesis.
- **Survivorship-free prices** for the S&P 100. Yahoo drops delisted members, so `pead-sp100-sue` chooses only from the members that survive (#231).

## Literature issues opened

None. López de Prado (2016) is in `docs/literature/hierarchical-risk-parity.md`. Bernard and Thomas (1989) is in `docs/literature/post-earnings-drift.md`. McConnell and Xu (2008) is #1314, Lakonishok and Smidt (1988) is #1313, Cieslak, Morse and Vissing-Jorgensen (2019) is #1298, and Banati, van Hofwegen, Wander and Tremblay (2015) is #1635, all open.

## Note, 2026-12-12: protocol version 9

From 2026-12-12 (#2745), the PSR and the DSR allow for the lag-1 autocorrelation of the excess over bills (the 2026 form of López de Prado, Lipton and Zoonekynd). Its $\hat\rho_1$ is −0.099. A negative $\hat\rho_1$ makes the Sharpe ratio more certain. The rerun's DSR is 0.965, against 0.949 before, and the level is 0.95. The old formula on the same returns gives 0.949, so the formula moves the verdict. But the member `pead-sp100-sue` read too few earnings releases in this run (#2983, see the note on protocol 11). The other gating checks don't all pass, so the verdict is candidate, not paper trade.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, not the mean return. That check still fails. The verdict moves from "candidate" to "rejected" for another reason: the DSR is 0.945, against 0.965 before. The returns of the member `pead-sp100-sue` changed on the rerun. Its record has 13 more periods and a Sharpe ratio of 0.66, against 0.82, because the SEC filings that it reads now include the earnings releases that earlier pulls missed (#2769). #2983 showed that the protocol 9 record of that member was made on a store without those releases. So the DSR of 0.965 above was not correct, and this portfolio was not a candidate on the full data. The rerun for #3016 gives a DSR of 0.940.

## Note, 2026-12-30: rerun on the corrected SEC filings (#2768, #4857)

#4659 corrected how the SEC filings are read and reran `pead-sp100-sue`, but not this portfolio. This run is as of the same time as the earlier record. The sleeve now agrees with the strategy's own record on all but 2 of their 3,797 shared days. Both days are in 2011, and they differed before too. It differs from the earlier sleeve on 991 days, from 2016 to 2026. The run also has the earnings releases that #2722 filled in. `vnq-real-yield` alone moves on 9 days in 2008 and 2009, by at most 0.1 points. No check changes its result. One new warning says that the volume cap cut fills in `VNQ` in 224 periods (#4191).

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.05% | +5.18% |
| Sharpe ratio, net | +0.111 | +0.121 |
| Maximum drawdown | -65.4% | -64.6% |
| Deflated Sharpe ratio | 0.814 | 0.835 |

## Note, 2026-12-30: rerun after a fix to the dates of the earnings surprises (#4916)

The member `pead-sp100-sue` read some earnings surprises from the quarter before the one that a release reports. #4916 fixed that and reran the strategy. This run is as of the same time as the earlier record, on the same data. With the old pairing, the same run gives the earlier record's returns. So the fix alone changes the return on 1,618 of 16,347 shared periods. Only this sleeve's returns change, and they gain little, so the book changes little. The thesis still fails.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.18% | +5.19% |
| Sharpe ratio, net | +0.121 | +0.121 |
| Maximum drawdown | −64.6% | −64.6% |
| Deflated Sharpe ratio | 0.835 | 0.836 |

## Rerun with a registered spread (2026-12-30, #4951)

This portfolio holds a strategy that trades `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | candidate |
| Return a year, net | +5.19% | +7.41% |
| Sharpe ratio, net | +0.121 | +0.296 |
| Maximum drawdown | -64.6% | -41.6% |
| Costs, of capital | 4761.3% | 4698.0% |

The verdict changes from `rejected` to `candidate`.

## Note, 2027-01-02: rerun with the older earnings releases (#2762)

The member `pead-sp100-sue` now reads each earnings release since 2004. Before, it read only those in EDGAR's list of recent filings. This run is as of the same time as the earlier record, on the same data apart from the releases. Only this sleeve's returns change, and the other members' returns are the same on every period. So the older releases change the book's return on 3,520 of 16,347 shared periods. No check changes its result.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Periods | 16,347 | 16,347 |
| Return a year, net | +7.41% | +7.52% |
| Sharpe ratio, net | +0.296 | +0.303 |
| Sharpe ratio, buy and hold | +0.693 | +0.693 |
| Maximum drawdown | −41.6% | −41.6% |
| Deflated Sharpe ratio | 0.991 | 0.993 |

The book gains a little. Its Sharpe ratio is still below those of `fomc-cycle-even-weeks` (+0.365) and `pead-sp100-sue` (+0.360) alone in the same run. So the thesis still fails.

## Note, 2027-01-03: rerun with each surprise as it was first known (#5189)

The member `pead-sp100-sue` now uses each quarter's EPS as it was known at each earnings surprise. Before, a later restatement could move or change an older surprise. This run is as of the same time as the earlier record, on the same data. Only this sleeve's returns change, and the other members' returns are the same on every period. So the fix changes the book's return on 135 of 16,347 days by more than 0.001%. No check changes its result.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Periods | 16,347 | 16,347 |
| Return a year, net | +7.52% | +7.54% |
| Sharpe ratio, net | +0.303 | +0.305 |
| Sharpe ratio, buy and hold | +0.693 | +0.693 |
| Maximum drawdown | −41.6% | −41.6% |
| Deflated Sharpe ratio | 0.993 | 0.993 |

The book gains almost nothing. Its Sharpe ratio is still far below buy-and-hold's (+0.693). So the thesis still fails.
