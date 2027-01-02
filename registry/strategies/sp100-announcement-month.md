# S&P 100 stocks in the weeks around their expected results

Draw `draw-1216063652`: an explore draw for a weekly strategy in the equities market. This thesis is committed before any test.

## In brief

- **Claim:** S&P 100 stocks earn more in the weeks around their expected quarterly results.
- **Rule:** Each week, hold the members 70 to 120 days after their last release or within 6 days of one, in equal shares.
- **Result:** Sharpe +0.49 against buy-and-hold's +1.01 from 2009 to 2026, with a drawdown of 33% against 36%; candidate.

## The claim

A stock earns more in the weeks when it is expected to announce its quarterly results than in other weeks. Each week, hold in equal shares the S&P 100 members that are in such a window. The strategy beats 1/N of the same members after costs and tax.

## The mechanism

Frazzini and Lamont (2007, #1365) report an earnings announcement premium: stocks earn more in the months when they are expected to announce. The announcement month can be predicted from the earlier announcements, so the rule needs no knowledge of the news. Their explanation is attention. An announcement draws the attention of investors who buy rather than sell, because few of them hold short positions. So demand rises before and at the announcement, and the price rises with it. A second reason is risk: results news is a risk that cannot be diversified away completely, so the holders of a stock at its announcement get paid for it.

The losers are the investors who buy on attention at the announcement and pay the higher price, and the holders who sell before the announcement to avoid its risk.

## The sources

- **Frazzini and Lamont (2007),** "The Earnings Announcement Premium and Trading Volume", NBER Working Paper 13090, literature issue #1365. No review of it is in `docs/literature/`, and this unattended run reads no external page. So this thesis gives its publication year from the citation, 2007, and gives no sample end. It does not guess one.
- **The research report on ABBV,** section 8, via `docs/tickers/ABBV.md`, with `data_through: 2026-12-09`. It proposes this idea, and says that results days moved `ABBV` three times as much as other days (section 4). That is a read of the full history of one stock, so the idea carries hindsight. The spec sets `source` with `sample_end: 2026-12-09`, and the test counts as a trial.
- **[Post-earnings drift](../../docs/literature/post-earnings-drift.md)** and `pead-sp100-next-announcement` (rejected). That unit held the members with a positive surprise from 80 to 100 days after their last release. This unit holds every member near its release, whatever its last surprise, and it is a new family: its mechanism is the premium at the announcement, not the drift after a surprise.

## What the dependency graph says

The graph gives no edge to this rule. The ABBV report (section 4) describes the results days as events, not as edges from a series. The rule reads only each member's own release dates. It does not agree or disagree with an edge, and it names none.

## The rule

- **Universe:** the 157 tickers of `pead-sp100-sue`. A ticker is a candidate only while it is a member of the S&P 100 as known then (`member(sp100) > 0`).
- **Window:** `since(earnings)` counts the calendar days since the member's latest 8-K Item 2.02 release with a seasonal EPS change, as known then. Releases come about 91 days apart. A member is in its window when the count is from 70 to 120 days (the weeks before the next release), or from 0 to 6 days (the week of and after the release). So the strategy holds a member through its release and for about one week after.
- **Sizing:** equal weights over the members in their window, long only. Three-month Treasury bills when none qualify.
- **Horizon:** weekly.
- **Parameters:** `open_day: 70`, `close_day: 120`, `after_day: 6`. These are fixed here and are not tuned. The idea in the report uses the month of the release a year before. This rule uses the latest release a quarter before, which the grammar can read, and which also follows a company whose calendar changed in the year.
- **Benchmark:** 1/N buy-and-hold of the universe, as for the other S&P 100 units.

## The result expected, and what refutes it

About a third of the members are in their window at a time, so the strategy holds about 30 stocks. Expected: a Sharpe ratio above that of 1/N of the members, with a similar drawdown, because the premium adds return without removing the market's risk. The weekly turns cost more than buy-and-hold.

Refuted if its Sharpe ratio after costs and tax does not beat 1/N of the members, or if the deflated Sharpe ratio is under 0.95.

## The result

**Note, 2026-12-25 (#4329): rerun after a data fix, still candidate.** `MRK` read Schering-Plough's filings from before the merger of 2009-11-03, because the merged company kept that CIK. It now reads Old Merck's. At the same date, the Sharpe ratio is +0.584, against +0.597. The return a year is 11.00%, against 11.28%. The DSR is 0.993, against 0.994.

The test: `uv run python scripts/backtest.py sp100-announcement-month`. It ran on Yahoo Finance and Alpha Vantage daily bars, Wikipedia's `sp100` index history, SEC EDGAR 8-K Item 2.02 releases and real-time `sec-xbrl` `eps_diluted_q` filings, from 2009-08-04 to 2026-12-15 (4,369 periods). Three members have no `eps_diluted_q` series (CIKs 1067983, 1403161 and 65100), so they have no `since(earnings)` and are never held. Idle cash earns FRED's three-month bill rate, and fills pay IBKR costs and spreads. The returns are before UK tax.

**Verdict label: candidate.** The look-ahead oracle, the deflated Sharpe ratio (DSR 0.995 against 0.95, over 1 trial) and the position check passed. The DSR is measured over the bills, not over the benchmark. StepM and the excess after costs and tax failed: its Sharpe ratio over the bills was 0.022 a period below the benchmark's. So the label says only that the strategy earned more than bills. It does not say that it beat the market.

| Metric | Strategy, net | 1/N, reset weekly | Buy and hold |
| --- | --- | --- | --- |
| A year | +11.7% | +13.6% | +17.6% |
| Sharpe ratio | +0.62 | +0.79 | +0.97 |
| Max drawdown | −38.9% | −38.1% | −36.2% |

It held stocks on 93.9% of the periods. Turnover was 15.7% of capital a period, and the costs over the whole test came to 93% of the starting capital. The costs took 18% of the Sharpe ratio before costs, within Carver's third. So before costs its Sharpe ratio was about +0.75, still below 1/N's +0.79 after costs. On the periods it held stocks, it earned +0.050% a period, against +0.067% for the benchmark on the same periods. The exposure-matched null put its in-market return below every draw, so it does not qualify for the shared pool. On the Fama–French five factors and momentum, its alpha was −0.004 with a standard error of 0.032, which is no different from zero. Its market beta was 0.90, with a small positive loading on profitability (RMW, 0.18) and a small negative one on momentum (−0.09).

**The thesis did not hold.** Both refutation conditions are about the benchmark, and the first triggered: its Sharpe ratio after costs and tax did not beat 1/N of the members, nor buy-and-hold. The DSR passed, but only against bills. The stocks near their releases earned less than the universe on the same days, also before costs. So in S&P 100 stocks from 2009, the run gives no evidence of the earnings announcement premium. That agrees with `pead-sp100-next-announcement`, which held a subset of these stocks in the same window and also lost to 1/N.

**The `after the source` check.** The split is at the ABBV report's `data_through`, 2026-12-09. Only 4 periods come after it, too few to read, so this check says nothing. The whole test is in sample for the report's idea. The paper's own sample ends long before 2009, but this run gives no date for it (see the sources).

## What it did without

- **Announcement dates.** The rule has no calendar of expected releases. It uses a fixed 70 to 120 days after the last release, and 0 to 6 days after one. A release earlier than day 70 is held only from its own week. `since(earnings)` can start late, when the quarter's EPS was filed after the release. Recorded under `wanted`.
- **The paper's prediction.** Frazzini and Lamont predict the month from the release a year before, and they also sort on the rise in volume at announcements. This rule uses the release a quarter before and no volume.
- **Delisted members.** The universe is `pead-sp100-sue`'s, with 17 delisted members from Alpha Vantage. Sixteen former members are still missing, so a little survivorship bias remains.
- **The source's dates.** No review of Frazzini and Lamont is in `docs/literature/`, and this unattended run read no external page. So the spec gives no sample end for the paper.

## Literature issues opened

- None. Frazzini and Lamont (2007) is already open as #1365. Its review would give the paper's sample end, so that a rerun could split the test there.

## Note, 2026-12-30: rerun after a fix to the dates of the earnings surprises (#4916)

Before, a release could take the EPS change of the quarter before the one that it reports, when the new 10-Q was not filed yet. `since(earnings)` then counted from the 8-K. Now it counts from the filing of the quarter's own EPS, which is often days or weeks later. This run is as of the same time as the earlier record, on the same data. With the old pairing, the same run gives the earlier record's returns. So the fix alone changes the return on 2,074 of 4,377 shared periods. So part of the earlier Sharpe ratio came from the wrong dates. The thesis still fails: the strategy is below 1/N and buy-and-hold. The window also starts later than the release for more companies, as *What it did without* says.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +11.78% | +9.76% |
| Sharpe ratio, net | +0.619 | +0.517 |
| Maximum drawdown | −39.3% | −34.5% |
| Deflated Sharpe ratio | 0.995 | 0.985 |

## Note, 2027-01-02: rerun with the older earnings releases (#2762)

Before, `sec-edgar` held only the releases in EDGAR's list of recent filings. For many members, those start years after the test does. Now it holds each release since 2004. This run is as of the same time as the earlier record. On the old releases, the same run gives the earlier record's returns, so the older releases alone change the return on 3,843 of 4,377 shared periods. The test starts on 2009-05-12, not 2009-08-04.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Periods | 4,377 | 4,435 |
| Return a year, net | +9.76% | +8.44% |
| Sharpe ratio, net | +0.517 | +0.492 |
| Sharpe ratio, buy and hold | +0.989 | +1.010 |
| Maximum drawdown | −34.5% | −33.2% |
| Deflated Sharpe ratio | 0.985 | 0.981 |

The rule now sees the results dates of companies that it skipped before. It holds stocks on 4,386 of 4,435 periods, against 4,072 of 4,377. The Sharpe ratio falls a little, and it is still below buy-and-hold's and 1/N's (+0.841). So the thesis still fails.

## Note, 2027-01-03: rerun with each surprise as it was first known (#5189)

Before, a later restatement of a quarter's EPS moved an older earnings surprise to another date, or changed its value. Now each surprise uses each quarter's EPS as it was known then. This run is as of the same time as the earlier record, on the same data. With the old code, the same run gives the earlier record's returns. So the fix alone changes the return on 229 of 4,435 days by more than 0.001%.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Periods | 4,435 | 4,435 |
| Return a year, net | +8.44% | +8.39% |
| Sharpe ratio, net | +0.492 | +0.489 |
| Sharpe ratio, buy and hold | +1.010 | +1.010 |
| Maximum drawdown | −33.2% | −33.2% |
| Deflated Sharpe ratio | 0.981 | 0.980 |

The release that a rule counts its days from moves for a few companies, so the book changes little. No check changes its result. The Sharpe ratio is still below 1/N's (+0.841). So the thesis still fails.
