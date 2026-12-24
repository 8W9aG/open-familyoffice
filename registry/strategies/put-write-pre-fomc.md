# Put-writing on the S&P 500 only into scheduled FOMC statements

Draw `draw-1224101233`: an explore draw for a daily strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** A seller of S&P 500 puts who acts only into scheduled FOMC statements earns more than bills.
- **Rule:** Hold `CBOE-PUT` from the close before each scheduled FOMC statement to the close on its day, else bills.
- **Result:** Return of +2.6% a year against bills' +1.6% from 2007 to 2026, with a drawdown of 1.9%; rejected.

## The claim

Hold `CBOE-PUT` (Treasury bills with a one-month at-the-money put on the S&P 500 sold each month) from the close on the eve of each scheduled FOMC statement to the close on the statement's day. Hold three-month Treasury bills at all other times. This earns more than bills after costs and UK tax.

## The mechanism

Two payments fall in the same day.

- **The drift.** The S&P 500 has risen in the hours before scheduled FOMC statements. A sold at-the-money put gains when the index rises.
- **The premium.** Before a scheduled statement, the holder of a put pays for insurance against a bad surprise. When the statement is out, that uncertainty is gone, and the put's implied volatility should fall. The seller of the put keeps the difference.

The other side is the investor who buys insurance into the statement, and pays more for it than the risk is worth on average. A seller who acts only on these days carries the risk of a crash on about 8 days a year, not on all of them.

The case against it has three parts. The drift is public since 2011, and it was weaker after that. A sold put gains less than the index in a large rise, and it loses almost as much in a large fall. The index sells its put on the third Friday, so on many statement days the put is no longer at the money, or has little premium left.

## The sources

- Lucca, D. O. and Moench, E. (2015). The Pre-FOMC Announcement Drift. *Journal of Finance* 70(1). Its review is `docs/literature/pre-fomc-drift.md`. The intraday sample ends in March 2011, and the journal version is of 2015. It tests stock indices, Treasuries and money-market futures, not option selling. Its main window ends before the statement. The close-to-close window here is the paper's own check, and it holds the reaction to the statement too.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500 from 1996 to 2003. It does not test days with announcements.

That implied volatility falls when a scheduled statement is out is this thesis's own step. No page in `docs/literature/` tests it.

**Hindsight.** I read the results of the same window on `SPY` before I wrote this. `pre-fomc-drift` has a net Sharpe ratio of +0.30 from 1994 to 2026, and is rejected. Its review measures a mean return on the statement's day of 12 bps from April 2011 to October 2026, with a t-statistic of 1.2, and of only 2 to 5 bps since 2016. `CBOE-PUT` moves with `SPY`, so this test is not independent of that one. The new part is the option premium.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. So the thesis uses no edge.

## The exact rule

- Ticker: `CBOE-PUT`. Benchmark: bills, which are the collateral of the put.
- Each day, read `fomc.ahead` from the macro calendar: the weekdays to the next scheduled statement, as known then. When it is 1, buy at that day's close and sell at the next close. Otherwise hold bills.
- Parameter: `lead: 1`, one day, the paper's close-to-close check. It is not tuned, and this draw will try no other value.

## The result expected, and what refutes it

Expected: about 160 statements from 2007, a mean of 10 to 20 bps on each before costs, and a round trip of about 3 bps. That gives about 1% a year over bills, with a Sharpe ratio of 0.2 to 0.4. With so few events, the test has little power, and `rejected` is the likely label even if the edge is real.

Refuted if any of these is true:

- The mean return over bills, net of costs, is at or below 0.
- The mean return over bills on the statement days is at or below the mean on all other days that `CBOE-PUT` is held.
- The mean return over bills after March 2011, the end of the source's sample, is at or below 0.

One more figure tests the mechanism: `CBOE-PUT`'s return on the statement days less its beta times `SPY`'s return. If it is at or below 0, the option premium adds nothing to the drift.

## The test

`uv run python scripts/backtest.py put-write-pre-fomc`, on 2026-12-24, on daily bars from 2007-01-05 to 2026-12-23 (5,024 periods), with costs. It holds `CBOE-PUT` on 159 days, one for each scheduled statement.

**The first run was wrong, and I saw its result.** The first spec used the condition of `pre-fomc-drift`, `fomc.ahead` = 1, as the exact rule above says. A Cboe bar starts at 00:00 UTC, before New York's day begins. So the rule read the countdown of the day before, and held `CBOE-PUT` on the day after each statement, on all 159 events. It lost 17.5 bps an event over bills. I checked the dates because that loss looked wrong. The spec now holds when a statement falls in the next 48 hours and not in the next 24. Its 159 days are the same days that `pre-fomc-drift` holds. The window is the thesis's, and only the way to say it changed. #4101 records the trap. A person who sees a bad result first and then finds a fault can fool themselves, so the first run counts against the result below.

**The family.** This unit is in the family `pre-fomc-drift`. I put it there after I saw the verdict. Alone, over 1 trial, it had a deflated Sharpe ratio of 0.977 and the label `paper trade`. But it takes the source and the window of `pre-fomc-drift`, on a ticker that moves with `SPY`, and I read that unit's results before I wrote the thesis. So one trial is not the true count. I ran the seven other members again, so that each record counts 8 trials.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.926 over the family's 8 trials, below the level of 0.95. The other gates pass. StepM rejects a zero alpha at a family-wise error of 10%. The monthly Sharpe ratio over bills is 0.23 (one-sided p = 0.056, after costs and UK tax).

| 2007 to 2026 | The rule, net | Bills |
| --- | --- | --- |
| Total | +67.3% | +38.0% |
| Return a year | +2.6% | +1.6% |
| Volatility | 2.2% | 0.2% |
| Sharpe ratio | +0.45 | |
| Max drawdown | −1.9% | 0.0% |

These figures are net of costs and before UK tax. Only the verdict's excess over bills is after it.

- **The count of trials decides the label.** Over 1 trial, the deflated Sharpe ratio is 0.977. Over the misaligned run and this one, it is 0.64, by my own computation with the harness's function.
- **Costs** took 7.3% of capital over the 20 years, and 10% of the Sharpe ratio before costs.
- **Timing:** against `CBOE-PUT` held at random times with the same exposure, the rule is at the 92nd percentile (p = 0.079). The shared pool needs 0.05.
- **Factors:** the alpha after the Fama–French five factors and momentum is +0.8% a year (standard error 0.5%).

**By span.** The rest of this section is my own computation from the daily returns in the records. Each figure is a mean over bills in bps a day, with its standard error. The first column is net of costs. The others are the ticker held, on the statement days or on all other days.

| Span | Statements | The rule, net | CBOE-PUT, statement days | CBOE-PUT, other days | SPY, statement days |
| --- | --- | --- | --- | --- | --- |
| 2007 to March 2011 | 34 | +26 (15) | +28 (16) | +1 (4) | +78 (27) |
| April 2011 to 2015 | 38 | +23 (16) | +25 (16) | +2 (2) | +32 (21) |
| 2016 to 2019 | 32 | −6 (7) | −4 (7) | +2 (2) | −10 (11) |
| 2020 to 2026 | 55 | +12 (10) | +14 (10) | +2 (2) | +10 (17) |
| All | 159 | +14 (6) | +16 (6) | +2 (1) | +26 (10) |

The columns for `CBOE-PUT` come from the record of `put-write-variance-managed`, which starts on 2007-02-06, so they leave out the first statement.

**Did the thesis hold?** None of the three refutations came true. The mean over bills is +14.2 bps net on each statement day. It is above the mean of the other days, and it is +10.9 bps after March 2011. But the evidence is weak, and the part that is new failed.

- **The option premium adds nothing.** On the other days, `CBOE-PUT` moves 0.64 for each 1 that `SPY` moves. With that beta, its return on the statement days less `SPY`'s part is −0.4 bps (standard error 3.8). With the beta of the statement days themselves, 0.50, it is +3.0 bps (standard error 3.7). Neither is separated from zero. So the rule earns `SPY`'s drift at about half the size, and not a payment for insurance.
- **After the source's sample, the mean is not separated from zero.** It is +10.9 bps with a standard error of 6.7.
- **Few events carry it.** Without the five best statement days, the mean is +4.9 bps (standard error 4.5). The two best are 2011-08-09 (+4.6%) and 2008-03-18 (+3.8%), both rebounds in a crisis. Of the 159 days, 88 were positive.
- **The drawdown is small because the rule is in the market on 3% of days.** That is not evidence of low risk on those days. The worst one lost 1.9%.

**The rest of the family.** With 8 trials in place of 7, no member's verdict changed. `pre-fomc-drift-hourly` stays a candidate, and the other six stay rejected. Their deflated Sharpe ratios moved by at most 0.02. Part of that is a new estimate of `SPY`'s costs, which moved a day's return by at most 0.2 bps in the two records that I compared.

## What it had to do without

- **Prices before 2007.** Cboe's file has only 7 rows of `CBOE-PUT` before then. So 103 of the 137 statements from 1994 to March 2011 are missing, and only 34 are left.
- **A close before the statement.** The index has one close a day. So the rule holds the reaction to the statement, which the source's main window leaves out.
- **The put's implied volatility.** The index gives only a level. So the fall in the premium is found from what `SPY` doesn't explain, and not measured.

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue.
