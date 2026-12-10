# Four daily bond rules, one of each family, equal weights

Draw `draw-1210133341`: an explore draw for a daily portfolio in the bonds market. This thesis was written before any test.

The draw suggested `commodity-futures-same-season-broad`, `crypto-mayer-multiple`, `emotion-anger-jump-21d`, `precious-metals-overnight-gld` and `treasury-curve-carry`, with `hrp` weighting. None of the five is a daily bond rule: `treasury-curve-carry` trades bonds, but it is monthly, and the other four trade commodities, crypto or equities. So this portfolio holds the registry's daily bond rules instead.

There are five families of daily bond rules. The portfolio holds the first unit of each family, the unit that the others revise, and not the member with the best result. Choosing a member by its result would be a selection that the trial count doesn't see. It leaves out one of the five:

- `tlt-post-auction` (TLT), the first unit of its family. `tlt-auction-cycle` revises it.
- `treasury-month-end` (IEF), the first unit of its family. `treasury-month-end-tlt` revises it.
- `ief-announcement-day` (IEF), the first unit of its family. `tlt-announcement-day` and `tlt-payroll-week-trend` revise it.
- `hyg-total-return-trend` (HYG), which is alone in its family.
- Left out: `vwehx-stale-nav-equity-lead` (VWEHX). Its own write-up says that it can't be traded as tested: Vanguard's frequent-trading policy bars a purchase into a fund within 30 days of a redemption from it. A portfolio that can go live must hold only rules that can trade.

**The weighting is `equal`, not the suggested `hrp`.** Four earlier portfolios (`commodities-hourly-minvar`, `futures-hourly-clock-hrp`, `equities-hourly-clock-hrp` and `equities-daily-four-rules-hrp`) found that a windowed weighting gives a sleeve in bills weight 0. So on a day when only one sleeve holds, the whole book holds that sleeve. Three of these four rules are in the market on 10% to 30% of days, so under `hrp` the book would mostly be one calendar rule at the size of the whole book. Equal weights read no variance, so each sleeve keeps a quarter of the book, in bills or not, as in `commodities-daily-trend-vix-equal`.

## In brief

- **Claim:** Four daily bond rules with a quarter of the book each give a higher Sharpe ratio over cash than their best member.
- **Rule:** Hold `tlt-post-auction`, `treasury-month-end`, `ief-announcement-day` and `hyg-total-return-trend` in equal fixed shares.
- **Result:** Sharpe −0.29 against buy-and-hold's +0.16 from 2002 to 2026, with a drawdown of 16% against 39%; rejected.

## The claim

Four daily bond rules, each with a quarter of the capital at all times, give one book whose Sharpe ratio over cash is higher than the best member's alone in the same run.

## The mechanism

Each rule holds bonds for part of the time, and bills for the rest:

- `tlt-post-auction` holds TLT for 5 calendar days after each 10-year, 20-year and 30-year Treasury auction (about 30% of days). Dealers who take the new supply sell it on to end investors in the days after, and the price recovers (Lou, Yan and Zhang 2013).
- `treasury-month-end` holds IEF over the last 3 weekdays of each month (about 14% of days). Bond index funds buy duration before each month's index rebalance (Hartley and Schwarz 2019).
- `ief-announcement-day` holds IEF over each payroll and PPI release day (about 10% of days). Bonds earn their premium over bills on the days of scheduled macro news (Jones, Lamont and Lumsdaine 1998).
- `hyg-total-return-trend` holds HYG while its total-return level is above its 20-day mean (about 64% of days). High-yield bonds trade rarely, so their marks follow news slowly (Choi, Kronlund and Oh 2022).

The three Treasury rules are calendar rules on different days of the month, so they overlap little. The fourth holds credit, not duration, and its risk is equity-like. So the four sleeves' returns should have low correlations. With fixed weights, the book's excess return is the mean of the four sleeves' excess returns, and its volatility is lower than the mean of their volatilities when the correlations are low. If each sleeve has a positive excess return over cash, the book's Sharpe ratio over cash can then be above each one's.

Who loses: the counterparties of each member's edge, if it has one: dealers who must sell auction supply, index funds that must buy duration at month end, investors who hold bonds only away from news days, and holders of high-yield funds whose prices lag. This portfolio adds no edge of its own. It spreads the risk across the four.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md` and cited by `fx-daily-cross-asset-invvol` for the gain from combining sleeves with low correlation. This portfolio rests on that argument only, with fixed weights. The spec has no `source`, so the backtest has no split at a source's date.
- The members' sources, as their write-ups give them.

**A selection to declare.** These are the first units of four of the five daily bond families, so I did not choose them by result from a larger set. But I know the members' results: each is `rejected`. In their records, the daily Sharpe ratio is +0.026 for `tlt-post-auction`, +0.006 for `treasury-month-end`, −0.047 for `ief-announcement-day` and +0.021 for `hyg-total-return-trend`. So this test is not out of sample.

## The dependency graph

None of the four rules rests on an edge from the dependency graph, and this portfolio adds none. Each member's rule reads only a calendar or its own ticker's prices.

## The exact rule

- Holdings: `tlt-post-auction`, `treasury-month-end`, `ief-announcement-day` and `hyg-total-return-trend`, each with the parameters of its registered spec.
- Weighting: `equal`, so each sleeve has a quarter of the book on each day, in bills or not.
- Horizon: `daily`, the horizon of the four holdings.
- Venue, tax and benchmarks: as the harness sets them for a portfolio: Interactive Brokers US stocks, the UK tax regime, `DTB3` for cash, buy-and-hold of the tickers, and each strategy alone. Orders on IEF from the two IEF sleeves net out before costs.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash a little above the best member's alone, with a volatility and a maximum drawdown much smaller than those of buy-and-hold of TLT, IEF and HYG. The book's mean exposure to bonds should be about a third, the mean of the four sleeves' times in the market.

The risk: two of the four members have a negative or near-zero Sharpe ratio. A mean that holds them can be below the best member, even with low correlations. A sleeve whose excess over cash is negative pulls the book down by its full quarter.

Refuted if the portfolio's Sharpe ratio over cash is not higher than that of each member alone in the same run.

## The result

The test: `uv run python scripts/backtest_portfolios.py --pull --only bonds-daily-four-founders-equal`, which runs `portfolios.evaluate_portfolio` and writes `backtests/portfolios/bonds-daily-four-founders-equal.json`. The data is Yahoo Finance daily bars of TLT, IEF and HYG, the macro calendar's auction and release dates, and FRED `DTB3`. The run goes from 2002-07-31 to 2026-12-09 (6,130 daily periods). `hyg-total-return-trend` holds only bills until HYG starts in 2007. Idle cash earns `DTB3`. Fills pay Interactive Brokers US stock costs and the quoted spreads, under the UK tax regime. The harness's benchmark is buy-and-hold of the tickers.

**Verdict label: rejected.** The look-ahead oracle and position (26.2% mean gross exposure) passed. The **deflated Sharpe ratio** failed (**DSR 0.076** against 0.95, over 1 trial). **StepM** does not reject zero alpha at a family-wise error of 10%. **Excess after costs and tax** failed: the mean excess over the benchmark is **−0.000080** a period. The pool-candidate check failed (null p = 1.000, in-market PSR 0.216). Warnings: `trading speed` failed, because costs take **69%** of the Sharpe ratio before costs; and a lower tail exponent of 2.51 ± 0.14 (#455). The run covers the financial crisis and the Covid crash, but not LTCM and Russia (#557).

I computed the table below from the record's daily series: the portfolio's net returns, each member's returns alone on the same days, the benchmark and the bill rate. The Sharpe ratios are annualised with √252. The portfolio's Sharpe over cash and the buy-and-hold row agree with the record's own figures.

| Net, 2002-07-31 to 2026-12-09 | Total | A year | Volatility | Raw Sharpe | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| **`bonds-daily-four-founders-equal`** | **+25.0%** | **+0.9%** | **2.8%** | **+0.34** | **−0.29** | **−15.6%** |
| `tlt-post-auction` alone | +111.3% | +3.1% | 8.2% | +0.42 | +0.20 | −38.3% |
| `treasury-month-end` alone | +5.8% | +0.2% | 2.7% | +0.10 | −0.56 | −18.6% |
| `ief-announcement-day` alone | −37.2% | −1.9% | 2.5% | −0.74 | −1.44 | −41.6% |
| `hyg-total-return-trend` alone | +63.4% | +2.0% | 5.7% | +0.38 | +0.07 | −17.7% |
| Buy-and-hold of the tickers | +104.1% | +3.0% | 10.6% | +0.33 | +0.16 | −39.1% |
| Cash (`DTB3`) | +53.9% | +1.8% | — | — | — | 0.0% |

By calendar year:

| Year | Portfolio | Post-auction | Month end | Announcement day | HYG trend | Buy-and-hold | Cash |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2002 (from 31 July) | +1.9% | +7.9% | +1.3% | −2.1% | +0.6% | +9.0% | +0.6% |
| 2003 | +1.8% | +6.9% | −0.5% | −0.4% | +1.0% | +2.5% | +1.0% |
| 2004 | +2.1% | +8.9% | −2.1% | +0.1% | +1.4% | +5.7% | +1.4% |
| 2005 | +0.6% | +2.5% | −1.5% | −1.7% | +3.2% | +5.0% | +3.2% |
| 2006 | +4.6% | +5.5% | +4.1% | +3.6% | +4.9% | +0.9% | +4.9% |
| 2007 | +3.8% | +4.5% | +5.5% | −1.6% | +7.0% | +9.6% | +4.6% |
| 2008 | +3.4% | +16.0% | +2.6% | −2.7% | −2.3% | +25.4% | +1.5% |
| 2009 | +1.1% | +6.4% | −4.0% | −9.2% | +12.0% | −15.4% | +0.2% |
| 2010 | +2.7% | +10.3% | −1.5% | −4.6% | +7.0% | +8.6% | +0.1% |
| 2011 | +3.4% | +10.7% | +3.4% | −3.3% | +2.8% | +24.2% | +0.1% |
| 2012 | −1.5% | −2.5% | −3.2% | −3.2% | +3.0% | +2.7% | +0.1% |
| 2013 | −0.6% | +0.6% | −4.5% | −2.4% | +4.3% | −10.3% | +0.1% |
| 2014 | +1.6% | +9.1% | −2.9% | +0.9% | −0.5% | +18.0% | +0.0% |
| 2015 | −1.1% | +5.0% | −2.8% | −0.9% | −5.5% | −0.7% | +0.1% |
| 2016 | −1.6% | −6.6% | −0.3% | −2.2% | +3.0% | +0.8% | +0.3% |
| 2017 | +0.6% | +3.5% | −0.2% | −2.8% | +2.2% | +5.8% | +0.9% |
| 2018 | −0.9% | +3.1% | −1.3% | −1.5% | −3.7% | −0.8% | +2.0% |
| 2019 | +3.3% | +4.3% | +3.5% | −1.8% | +7.5% | +11.0% | +2.1% |
| 2020 | +3.8% | +10.2% | +1.4% | −3.2% | +6.0% | +14.4% | +0.4% |
| 2021 | −2.4% | −4.4% | +1.6% | −3.1% | −3.6% | −4.3% | +0.0% |
| 2022 | −8.8% | −17.9% | −1.1% | −7.9% | −8.3% | −24.8% | +2.0% |
| 2023 | −0.6% | −7.9% | +2.1% | +1.7% | +1.3% | +2.7% | +5.2% |
| 2024 | −0.9% | −9.6% | +5.5% | −1.1% | +2.2% | −5.1% | +5.2% |
| 2025 | +4.1% | +7.2% | +2.5% | +3.3% | +3.6% | +5.5% | +4.2% |
| 2026 (to 9 December) | +3.1% | +9.5% | −0.9% | +1.2% | +2.8% | −3.1% | +3.6% |

The members' daily returns over cash have correlations from −0.02 to +0.15. The record's contributions to the mean daily return are +0.0000339 from `tlt-post-auction`, +0.0000027 from `treasury-month-end`, −0.0000186 from `ief-announcement-day` and +0.0000216 from `hyg-total-return-trend`.

**Did the thesis hold? No.** Its refutation was that the portfolio's Sharpe ratio over cash is not higher than that of each member alone in the same run. It is −0.29, below `tlt-post-auction` (+0.20) and `hyg-total-return-trend` (+0.07). It is above only `treasury-month-end` (−0.56) and `ief-announcement-day` (−1.44).

The part of the mechanism about correlation held: the four sleeves' returns over cash are almost uncorrelated, and the book's volatility (2.8%) is about that of its quietest member. The volatility and the drawdown are much smaller than buy-and-hold's (10.6% and −39.1%), as expected. But low correlation can't make a positive Sharpe ratio from sleeves whose mean excess over cash is negative. Two of the four members lose to cash: over the run, `treasury-month-end` earns 1.6 points a year less than cash, and `ief-announcement-day` 3.7 points less. With fixed quarters, the book's excess is the mean of the four, and that mean is below 0. So the risk that the thesis named is what happened. The `equal` weighting did what it was chosen for: no calendar sleeve held the whole book, and the drawdown is 15.6%, not that of one sleeve at four times its size.

`ief-announcement-day` loses even though it holds IEF on only about 10% of days. Each holding lasts one or two days, so the book pays a round trip for each payroll and PPI release, and the bond return on those days doesn't cover it. Costs take 69% of the book's Sharpe ratio before costs.

There is no `source` in the spec, so the harness has no `after the source` check.

## What it did without

- **An out-of-sample choice of sleeves.** The rule took the first unit of each family, not the best, but I knew each member's result before I wrote the thesis.
- **The fifth family.** `vwehx-stale-nav-equity-lead` has the best Sharpe ratio of the five first units, but a mutual fund's frequent-trading policy stops it from trading as tested.
- **A longer high-yield history.** HYG starts in 2007, so the credit sleeve is in bills for the first five years.

## Literature issues opened

None. Maillard, Roncalli and Teïletche (2010) is in `docs/literature/equal-risk-contribution.md`. Lou, Yan and Zhang (2013) is #1376, Hartley and Schwarz (2019) is #1207, Jones, Lamont and Lumsdaine (1998) is #1578, and Choi, Kronlund and Oh (2022) is #1623, all open.
