# Post-earnings drift at the next announcement in S&P 100 stocks

Draw `draw-1209075517`: a revise draw for a daily strategy in the equities market. It revises `pead-sp100-sue`, and it is a new trial in that unit's family. This thesis is committed before any test.

## In brief

- **Claim:** A positive earnings surprise predicts a gain in the days through the next quarterly release.
- **Rule:** Hold the top 10 S&P 100 members by positive SUE from 80 to 100 days after their last release, else bills.
- **Result:** Sharpe +0.26 against buy-and-hold's +0.97 from 2010 to 2026, with a drawdown of 52% against 36%; rejected.

## The claim

A stock with a positive earnings surprise in one quarter earns more than other stocks in the days just before its next quarterly release, and through that release. Hold the S&P 100 members with a positive standardised unexpected earnings (SUE) only in that window, and hold bills at other times.

## What failed in `pead-sp100-sue`

`pead-sp100-sue` held the 10 members with the highest positive SUE every day, from each release to the next. It earned a Sharpe of +0.33 against 1/N's +0.79 from 2011 to 2026, and costs took 73% of its gross Sharpe. Before costs, the top SUE decile earned no more than the mean release over 60 trading days (−0.22%, `t = −0.24`). So holding the whole quarter paid for a drift that was not there in modern mega-caps.

This revision does not hold the whole quarter. It holds only the days where Bernard and Thomas (1989) found the largest part of the large-firm drift: the days around the next release. It does not use the parent's measured returns by quintile or by day to choose the window. The window comes from the source, and its parameters are fixed below before any test.

## The mechanism

Seasonal changes in quarterly earnings are positively autocorrelated for three quarters. Bernard and Thomas (1989) show that prices act as if investors ignore this, and treat earnings as a seasonal random walk. So a positive surprise this quarter predicts a positive change next quarter, which the market does not expect. That part of the error is corrected when the next quarter's earnings are released. In their Table 5, the top less bottom SUE decile of large firms earned 0.68% in the five trading days [−4, 0] around the next announcement, 25% of the large firms' 60-day drift (2.74%), in about 8% of its days.

The loser is the investor who sells into the next release at a price that does not include the predictable part of the next surprise.

A second effect can give the same result without any SUE information. Stocks earn more on average in the days around their expected announcements (the earnings announcement premium). This strategy holds only stocks near a release, so it is exposed to that premium too. The write-up reports what the parent's measure can and cannot separate.

## The sources

- Bernard, V. L., & Thomas, J. K. (1989). Post-earnings-announcement drift: Delayed price response or risk premium? *Journal of Accounting Research*, 27(Supplement), 1–36. Reviewed in `docs/literature/post-earnings-drift.md`, which gives the sample as 1974 to 1986. Sample end: 1986. Published: 1989.
- McLean, R. D., & Pontiff, J. (2016). Does academic research destroy stock return predictability? *Journal of Finance*, 71(1), 5–32. Reviewed in `docs/literature/post-publication-decay.md`. The drift may be smaller after publication.
- The universe, the SUE measure and the index gate are the parent's, `pead-sp100-sue`.

## The exact rule

- Tickers: the parent's 157 tickers, the current and former S&P 100 members.
- Horizon: `daily`. The rule acts on every trading day.
- Inputs: `member(sp100)`, `earnings(sue)` (the latest release's SUE, as in the parent), and `since(earnings)`: the calendar days from the latest release with a known seasonal EPS change to the bar. This input is new, and its own PR adds it to the grammar before the test.
- Parameters: `zero: 0`, `top_n: 10`, `open_day: 80`, `close_day: 100`.
- Condition (`when`): `member(sp100) > $zero and earnings(sue) > $zero and since(earnings) >= $open_day and since(earnings) <= $close_day`.
- Signal (`score`): `earnings(sue)`.
- Sizing: `weights: equal`, `side: long`, `top: top_n`. Bills when no member qualifies.
- Why these numbers: S&P 100 companies release about every 91 calendar days. A window from day 80 starts about 7 trading days before a release on the usual date, so it covers Bernard and Thomas's [−4, 0] with a margin for a release that comes a few days early. The next release sets the count back to 0, so the position closes at the release's reacting close. Day 100 closes a position when a release is late or missing, so a stale surprise is not held. `top_n: 10` and `zero: 0` are the parent's.
- Benchmark: the default, 1/N buy-and-hold of the universe.

## The result expected, and what refutes it

Expected: a positive mean excess return over 1/N after costs and UK tax, with exposure-matched figures above the exposure-matched null. The strategy is in the market only part of the time, so the in-market return a year should be above 1/N's.

Refuted if the mean excess return after costs and tax is at or below zero, if the in-market Sharpe is at or below 1/N's, if DSR fails 0.95 over the family's trials, or if costs take more than a third of the gross Sharpe. A result that holds before costs only would mean the window is real but not tradable at these costs.

## The result

**Note, 2026-12-16 (#2983): the current record reads every Item 2.02 release.** The protocol 9 rerun (#2745) gave a Sharpe ratio of +0.14 from 2011-11-29. It was made on a store that had not yet received the releases that #2722 added. The protocol 11 rerun, and the record now, read all of them: Sharpe +0.02 against buy-and-hold's +0.98, DSR 0.187 over 2 trials, from 2011-11-08 to 2026-12-14. The verdict was rejected on both data sets.

**Note, 2026-12-12 (#2722): rerun with every Item 2.02 release in EDGAR's recent filings, still rejected.** The tick first pulled 118 of the 176 `sec-edgar` series before Item 2.02 was read, and later pulls kept only new events. So 30 companies held one release or none. With the missing releases, the rule holds stocks 68% of the time, against 56%. The return a year is −0.8%, against +1.6%, and the Sharpe ratio is +0.02, against +0.11. Buy-and-hold has a Sharpe ratio of +0.90. The DSR is 0.215 over 2 trials. The costs take 54% of the Sharpe ratio before costs, over Carver's limit of a third. The test runs from 2011-11-08 to 2026-12-11. The numbers below are from the earlier runs.

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 24.5% of the starting capital, against 122.4% before. The Sharpe ratio is +0.09, against −0.52, and the return a year is 1.0%, against −12.6%. Buy-and-hold has a Sharpe ratio of +0.88. The DSR is 0.325 over 2 trials, against 0.000. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

The test: `uv run python scripts/backtest.py pead-sp100-next-announcement --family`, after `since(earnings)` was added to the grammar in #2356. It ran on Yahoo Finance and Alpha Vantage daily bars, Wikipedia's `sp100` index history, SEC EDGAR 8-K Item 2.02 releases and real-time `sec-xbrl` `eps_diluted_q` filings, from 2011-11-29 to 2026-12-08 (3,778 trading days). Idle cash earns FRED's three-month bill rate, and fills pay IBKR costs and the harness's estimated spreads. The returns are before UK tax.

**Verdict label: rejected.** The look-ahead oracle and the position check passed. The deflated Sharpe ratio (DSR 0.000 against 0.95, over the family's 2 trials), StepM, and the excess after costs and tax (−0.001196 a period against 1/N) failed. It does not qualify for the shared pool: its in-market return was below every draw of the exposure-matched null.

| Metric | Strategy, net | 1/N | Buy and hold |
| --- | --- | --- | --- |
| A year | −12.6% | +13.6% | +19.2% |
| Sharpe ratio | −0.52 | +0.73 | +0.88 |
| Max drawdown | −88.0% | −38.2% | −34.0% |

It was in the market on 49.6% of the days (1,874 days). Turnover was 17.5% of capital a day, because each position lives about two weeks. The costs took 311% of the Sharpe ratio before costs, far over Carver's third. On the Fama–French five factors and momentum, its alpha was negative, about four standard errors below zero, with a market beta of 0.62.

**Before costs, and at a flat cost.** The harness estimates each stock's spread from daily ranges, which is probably too high for S&P 100 stocks (#2302). Here the costs were about 36 bp of each unit traded. So I took the run's sums from its record: the summed daily returns were −1.60 after costs, and the trading-speed check's share (311%) puts them at about +0.76 before costs. That is about +5.1% a year, an estimated Sharpe of about +0.25. At a flat 5 bp a unit traded, it is about +2.9% a year, a Sharpe of about +0.14. On the days it held stocks, it earned about +0.034% a day before costs, against 1/N's +0.063% on the same days. So the strategy lost to 1/N before any cost. The cost estimate makes the loss larger, but it does not cause it. These figures are estimates from the record's sums, not a second run, and they put all the costs on the days in the market.

**The thesis did not hold.** Every refutation condition triggered. The mean excess over 1/N after costs and tax was negative. The in-market Sharpe (−0.036 a day) was below 1/N's (+0.043). DSR failed, and costs took more than a third of the gross Sharpe. Before costs, the stocks with a positive surprise earned less in the days through their next release than the universe did on the same days. So, in modern S&P 100 stocks, the next-announcement part of Bernard and Thomas's drift is not there either, as with the 60-day drift that `pead-sp100-sue` tested. Large firms had the smallest next-announcement return in their own Table 5 (0.68% top less bottom decile), and this sample is 25 to 40 years after theirs (McLean and Pontiff 2016).

**The `after the source` check.** All 3,778 days are after the source's sample end (1986). The Sharpe ratio after it was −0.45 against the benchmark's +0.97, so no edge held after the source.

**The earnings announcement premium.** The thesis named a second effect: stocks may earn more near any announcement (Frazzini and Lamont 2007, open as #1365). This rule holds only stocks near a release, so it was exposed to that premium, and it still lost to 1/N. So the run gives no evidence of the premium in these stocks either. It can't separate the two effects, because it holds no stock with a negative surprise.

## What it did without

- **Announcement dates.** The rule has no calendar of expected releases, so it uses a fixed 80 to 100 days after the last release. A release earlier than day 80 is missed, and a release later than day 100 is not held. Recorded under `wanted`.
- **Quoted spreads.** The costs use the harness's range estimate for each stock (#2302). The estimates before costs and at 5 bp show that the result does not depend on it.
- **Concentration.** On many days only a few stocks qualify, and each takes an equal share. So the strategy's volatility (23.7% a year) was high for a book that was out of the market half the time. A cap per stock would keep the rest in bills, but it would not change the sign of the return before costs.
- **Delisted members.** On the first day, 93 of the index's about 100 members have prices here.

## Literature issues opened

- None. Bernard and Thomas (1989) and McLean and Pontiff (2016) are reviewed in `docs/literature/`. Frazzini and Lamont (2007), on the earnings announcement premium, is already open as #1365.

## Note, 2026-12-30: rerun after a fix to the dates of the earnings surprises (#4916)

Before, a release could take the surprise of the quarter before the one that it reports, when the new 10-Q was not filed yet. `since(earnings)` then counted from the wrong surprise. Now a release waits for its own quarter's EPS. This run is as of the same time as the earlier record, on the same data. With the old pairing, the same run gives the earlier record's returns. So the fix alone changes the return on 2,100 of 3,805 shared periods. With the correct dates, the days through the next release lost money after costs. The check on the maximum drawdown now fails too, because the drawdown is over the cap of 50%. This makes the thesis's failure clearer.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.49% | −3.27% |
| Sharpe ratio, net | +0.074 | −0.115 |
| Maximum drawdown | −48.9% | −62.9% |
| Deflated Sharpe ratio | 0.283 | 0.046 |

## Note, 2027-01-02: rerun with the older earnings releases (#2762)

Before, `sec-edgar` held only the releases in EDGAR's list of recent filings. For many members, those start years after the test does. Now it holds each release since 2004. This run is as of the same time as the earlier record. On the old releases, the same run gives the earlier record's returns, so the older releases alone change the return on 3,060 of 3,811 shared periods. The test starts on 2010-11-01, not 2011-10-31. Both DSRs count the family's three trials.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Periods | 3,811 | 4,063 |
| Return a year, net | −3.27% | +4.66% |
| Sharpe ratio, net | −0.115 | +0.255 |
| Sharpe ratio, buy and hold | +0.985 | +0.971 |
| Maximum drawdown | −62.9% | −52.3% |
| Deflated Sharpe ratio | 0.024 | 0.457 |

Part of the earlier loss came from the missing releases. The rule can hold a member only from 80 to 100 days after a release, and it is in the market on 3,332 of 4,063 periods now, against 2,533 of 3,811. It now gains a little after costs, and the check on the maximum drawdown passes. But the Sharpe ratio is still far below 1/N's (+0.793), and the DSR is below one half. So the thesis still fails.

## Note, 2027-01-03: rerun with each surprise as it was first known (#5189)

Before, a later restatement of a quarter's EPS moved an older earnings surprise to another date, or changed its value. Now each surprise uses each quarter's EPS as it was known then. This run is as of the same time as the earlier record, on the same data. With the old code, the same run gives the earlier record's returns. So the fix alone changes the return on 59 of 4,063 days by more than 0.001%. Both DSRs count the family's three trials.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Periods | 4,063 | 4,063 |
| Return a year, net | +4.66% | +4.81% |
| Sharpe ratio, net | +0.255 | +0.262 |
| Sharpe ratio, buy and hold | +0.971 | +0.971 |
| Maximum drawdown | −52.3% | −51.9% |
| Deflated Sharpe ratio | 0.457 | 0.455 |

The book changes little, and no check changes its result. The Sharpe ratio is still far below 1/N's (+0.793). So the thesis still fails.
