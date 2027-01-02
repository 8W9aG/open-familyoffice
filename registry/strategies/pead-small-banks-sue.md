# Post-earnings drift in small US banks

Issue #4954 asked for this test. The idea comes from section 8 of [the report on MVBF](../../docs/tickers/MVBF.md), with `data_through: 2026-12-29`. This thesis is committed before any test.

## In brief

- **Claim:** A small bank's price goes on rising for about 60 sessions after a positive earnings surprise.
- **Rule:** Each day, hold in equal shares the small US banks that had a positive surprise in the last 87 calendar days.
- **Result:** Sharpe +0.03 against buy-and-hold's +0.64 from 2012 to 2026, with a drawdown of 60% against 42%; rejected.

## The claim

A small bank's price goes on rising for about 60 sessions after an earnings release with a positive surprise. So a basket of such banks earns more, net of costs, than the equal-weighted basket of all of them.

## The mechanism

Investors expect a quarter's earnings to be near those of the same quarter a year before. They don't use what the last surprise says about the next one, so the price takes in the news slowly. [Bernard and Thomas](../../docs/literature/post-earnings-drift.md) found that the drift is larger in small firms: 5.32% between the top and bottom deciles over 60 days, against 2.74% in large firms. Few analysts follow a small bank, and a large fund can't trade it. The loser is the holder who sells too early after good news.

There are three reasons to doubt it:

- **Costs.** The same paper puts a small firm's round trip, doubled for both legs, at about 6% a quarter. That is more than the drift.
- **Later evidence.** [Our study of about 860 larger stocks a year](../../docs/analyses/event-surprise-wide.md) found no drift after a surprise that held after 2023. It tested 1 to 5 sessions.
- **The same quarter a year before isn't what the market expects of a bank.** Provisions for loan losses, and sales of a business, move a bank's EPS in ways that analysts can foresee.

## The sources

Bernard and Thomas (1989), with a sample from 1974 to 1986. The idea also carries hindsight from one stock: `MVBF` fell on after its miss of 2026-10-29. So `MVBF` isn't in the basket.

The dependency graph has no edge for this rule, and the rule uses none.

## The rule

- **Units:** the banks of [`small-banks`](../baskets/small-banks.yaml). Each traded under USD 10 million a day over its first 12 months from January 2013. Neither later size nor a return chose any of them.
- **Signal:** `earnings(sue)`, the change of diluted EPS from the same quarter a year before, over the standard deviation of the 8 changes before it. It is read when both the 8-K and the EPS are public.
- **Hold:** each bank with a positive SUE, for 87 calendar days after its release, in equal shares.
- **Limits:** a price of USD 5 or more as it traded, and a median traded value of USD 250,000 a day over 60 sessions.
- **Trading:** a weight moves only when its target differs from it by over a quarter.
- **Idle money** is in three-month Treasury bills.

The parameters were set before any return was read. There is one run, and it counts as a trial in the family of [`pead-sp100-sue`](pead-sp100-sue.md).

## Expected, and refuted if

I expect a small positive excess before costs, and none after them.

**The claim is refuted if** the mean daily return over the equal-weighted basket, net of costs, isn't above zero by two standard errors. The standard error allows for autocorrelation (Newey and West).

## The result

**The claim is refuted, and the verdict is rejected.** The rule trails the equal-weighted basket by 3.7 bp a day after costs. The Newey–West t-statistic is −4.7, where the claim needed +2.

**There is no signal before costs either.** So a cheaper way to trade doesn't save the rule.

One run was made, on 2026-12-30. The family now has three trials.

| From 2012-11-12 to 2026-12-29, net of costs | Strategy | Buy and hold of the basket | 1/N, reset daily |
| --- | ---: | ---: | ---: |
| Total return | +0.5% | +347.4% | +224.5% |
| Return a year | 0.0% | 11.2% | 8.9% |
| Volatility | 24.3% | 18.9% | |
| Sharpe ratio | 0.05 | 0.62 | 0.49 |
| Maximum drawdown | 59.8% | 41.8% | 44.8% |

These figures are before UK tax. The DSR is 0.09 against the level of 0.95.

### The test

The excess is the strategy's daily return less the basket's, in bp.

| Against | After costs | t | Before costs | t |
| --- | ---: | ---: | ---: | ---: |
| Buy and hold of the basket | −3.7 | −4.7 | +0.4 | +0.5 |
| 1/N, reset daily | −2.9 | −3.7 | −0.5 | −0.7 |
| Buy and hold, 2014 to 2019 | −5.0 | −4.0 | −1.5 | −1.2 |
| Buy and hold, 2020 to 2026 | −4.2 | −4.1 | +1.0 | +1.1 |

The answer is the same with 60 lags in the standard error in place of 9.

### The signal, position by position

The rule held a bank 3,279 times, for a median of 59 sessions. Before costs, a position gained 3.1% on average, and 59% of them made money. But the reset basket gained more over the same days: the mean excess is −0.7%, and 43% of the positions beat it. That basket's return before costs is too high, because a daily reset gains from the bounce of penny stocks that hardly trade. So read this as no drift, and not as proof of a fall.

### The costs

- **They took about 10.9% of the capital a year.** They are 79% of the Sharpe ratio before costs.
- **A fill cost about 54 bp a side,** with a quoted spread or with an estimated one. That is a round trip of about 1.1%, every 60 sessions.
- **Turnover is 7.9% of the capital a day.** The number of banks held changes in each earnings season, so each share changes too.

## What the test had to do without

- **Few banks at times.** The rule held fewer than 10 banks on 494 of the 3,554 days. About half of those days are before 2014. Without those days, the excess is −3.9 bp a day, with a t-statistic of −4.9.
- **The surprise isn't the analysts' one.** Alpha Vantage has no consensus for a delisted bank: none of the 40 that we asked for had a quarter. So the rule compares each quarter with the one a year before. A test with the consensus would hold only banks that are still listed.
- **Some banks are missing.** Those that left before 2014 aren't in the listing. Neither are 20 with no quarterly EPS, or no earnings 8-K, at the SEC. A bank whose name matches two companies is also left out. So the test says nothing about the crisis of 2008.
- **Six price series are cut.** `CARO`, `OBT`, `OPHC`, `LBC`, `WMPN` and `FFNW` had false bars, which `scripts/small_banks.py` lists. They were found and cut before the run.

## What it means

The result disagrees with Bernard and Thomas's drift in small firms, for this kind of firm and these years. It agrees with [our study of larger stocks](../../docs/analyses/event-surprise-wide.md), which found no drift that held after 2023. It also agrees with the paper's own warning, that the costs of small firms are as large as the drift.

A better spread or a slower trade wouldn't change the verdict, because the excess before costs is about zero. A measure of surprise that fits banks might. For example, it could leave out provisions and sales of a business. That would be a new trial, with its own thesis.

## Note, 2027-01-02: rerun with the older earnings releases (#2762)

Before, `sec-edgar` held only the releases in EDGAR's list of recent filings. For many banks, those start years after the test does. Now it holds each release since 2004. This run is as of the same time as the earlier record. The older releases change the return on 2,467 of 3,554 shared periods. On the old releases, the same run gives the earlier record's returns on all but 12 days. Ten of them are in October and November 2013. The largest difference is 0.26%, and together they add 0.03%. The first run's code gives the same 12 differences, so no later change of the code made them. I didn't find their cause. They are too small to move a check. The test starts on 2012-05-10, not 2012-11-12. Both DSRs count the family's three trials.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Periods | 3,554 | 3,681 |
| Return a year, net | +0.03% | −0.40% |
| Sharpe ratio, net | +0.053 | +0.031 |
| Sharpe ratio, buy and hold | +0.624 | +0.636 |
| Maximum drawdown | −59.8% | −60.4% |
| Deflated Sharpe ratio | 0.090 | 0.119 |

The older releases change little here. The Sharpe ratio after costs is still about zero, and far below 1/N's (+0.499). So the thesis still fails.

## Note, 2027-01-03: rerun with each surprise as it was first known (#5189)

Before, a later restatement of a quarter's EPS moved an older earnings surprise to another date, or changed its value. Now each surprise uses each quarter's EPS as it was known then. This run is as of the same time as the earlier record, on the same data. With the old code, the same run gives the earlier record's returns. So the fix alone changes the return on 325 of 3,681 days by more than 0.001%. Both DSRs count the family's three trials.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Periods | 3,681 | 3,681 |
| Return a year, net | −0.40% | −0.34% |
| Sharpe ratio, net | +0.031 | +0.034 |
| Sharpe ratio, buy and hold | +0.636 | +0.636 |
| Maximum drawdown | −60.4% | −60.3% |
| Deflated Sharpe ratio | 0.119 | 0.121 |

The book changes little, and no check changes its result. The Sharpe ratio after costs is still about zero, and far below 1/N's (+0.499). So the thesis still fails.
