# Out-of-the-money buy-writing on the S&P 500 into FOMC statements when VIX is above its 20-day mean

Draw `draw-1225033001`: a revise draw for `buy-write-pre-fomc-high-vix` (daily, options). It is the tenth trial in the `pre-fomc-drift` family, and `buy-write-pre-fomc-high-vix` stays published unchanged. I commit this thesis before any test.

## In brief

- **Claim:** Selling an S&P 500 call above the market, not at it, into FOMC statements when VIX is high earns more than bills from 1994.
- **Rule:** Hold `CBOE-BXMD` from the close before each scheduled FOMC statement to the close on its day when `fred.VIXCLS` exceeds its 20-day mean, else bills.
- **Result:** Return of +3.7% a year against bills' +2.8% from 1990 to 2026, with a drawdown of 2.6%; rejected.

## The claim

Hold `CBOE-BXMD` from the close on the eve of a scheduled FOMC statement to the close on its day, only when the last known VIX close is above its 20-trading-day mean. (`CBOE-BXMD` holds the S&P 500 and sells a one-month 30-delta call each month.) Hold three-month Treasury bills at all other times. From 1994, this earns more than bills after costs and UK tax. On the same days it also earns more per statement than the parent, which sells the call at the money.

The parent passed its gates as a `paper trade`, but it left two faults:

- **It never saw 1994 to March 2002.** `CBOE-BXM`'s spread record starts on 2002-03-22, so the harness left out about 65 scheduled statements. `CBOE-BXMD`'s spread record starts in 1986, so this test can start with the first statement that the Fed announced on the day, in February 1994.
- **Five statements carry much of the gain.** Without its five best, the parent's mean fell from +30.2 to +12.8 bps, with a standard error of 7.6 bps. An at-the-money call also cuts the gain on exactly the days when stocks jump. A 30-delta call leaves more of that gain, and the added years dilute the five days.

I change one thing only: the strike of the call. The entry, the exit and the VIX filter are the parent's.

## The mechanism

- **The premium for uncertainty.** Hu, Pan, Wang and Zhu (2022) argue that stocks earn a premium before scheduled news, when uncertainty has built up, and use the VIX to gauge it. A 30-delta covered call has a delta of about 0.7 when it is sold, against about 0.5 for one at the money. So it holds more of that premium.
- **The fall in implied volatility.** Once the statement is out, implied volatility should fall, and the seller of the call keeps the difference. This part is smaller for a 30-delta call than for one at the money, because its vega is smaller.

The loser is the investor who cuts stock exposure, or buys options, before a scheduled statement.

The case against has four parts. The rule is closer to `SPY` than the parent is, so it is even less a test of option selling. The bear market of 2000 to 2002 has high-VIX statements that fell. The added years are inside Lucca and Moench's sample, so they are out of sample for the parent's rule but not for the pre-FOMC drift. And the 10th trial raises the bar of the deflated Sharpe ratio.

## The sources

- Hu, G. X., Pan, J., Wang, J., and Zhu, H. (2022). Premium for heightened uncertainty: Explaining pre-announcement market returns. *Journal of Financial Economics* 145(3), 909–936. Working paper: NBER Working Paper 25817, May 2019. Issue #2633 tracks its review. Only its abstract has been read in this project, so I give no sample end. The spec sets `published: 2019`, as the parent does.
- Lucca, D. O. and Moench, E. (2015). The Pre-FOMC Announcement Drift. *Journal of Finance* 70(1), 329–371. Its review is `docs/literature/pre-fomc-drift.md`. Its intraday sample runs from September 1994 to March 2011. It finds no such drift before other macroeconomic news.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`.

**Hindsight.** I read the parent's full write-up first, with its results by period and its best days. I also know from `covered-call-otm-when-options-dear` that `CBOE-BXMD` beat `CBOE-BXM` when held all the time. So the span from 2002 is not new evidence. The new evidence is 1994 to March 2002, and I have computed nothing on it.

## What the dependency graph says

`CBOE-BXMD` has no report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` (the build as of 2020-01-01) names no edge onto it. This thesis uses no edge.

## The exact rule

- **Ticker:** `CBOE-BXMD`. **Benchmark:** cash (three-month Treasury bills, `fred.DTB3`).
- **Datasets:** `macro-calendar` (`fomc.statement`, `field: statement`) and `fred` (`VIXCLS`).
- **Condition:** hold `CBOE-BXMD` when all three are true at the time the rule acts:
  1. A scheduled statement falls within the next `lead_hours` (48).
  2. No scheduled statement falls within the next `near_hours` (24).
  3. The last known `VIXCLS` close is above its mean over `vix_window` (20) closes.
- **Otherwise:** three-month Treasury bills.
- **Parameters:** `lead_hours: 48`, `near_hours: 24`, `vix_window: 20`, all from the parent. I tune none of them.

## The result expected, and what refutes it

I expect about 260 statements from 1994, with 100 to 120 held, a mean net excess of +25 to +40 bps on a held day, and a Sharpe ratio of +0.4 to +0.6.

The thesis is refuted if any of these is true:

- The mean net excess over bills on the held days from February 1994 to 2002-03-25, which the parent could not see, is at or below 0.
- On the days that both rules hold from 2002-03-26, the mean net excess is at or below the parent's.
- Over the whole span, the mean gross excess on held days is at or below that on the skipped, low-VIX statement days.
- The mean net excess on the held days after 2019 is at or below 0.

I will also report the mean without the five best days, and the return that `SPY`'s beta does not explain. Neither one refutes the claim alone.

## The test

`uv run python scripts/backtest.py otm-buy-write-pre-fomc-high-vix --family` ran on 2026-12-25. It tested `CBOE-BXMD` on daily bars from 1990-02-01, when the VIX has 20 closes, to 2026-12-24 (9,287 periods). The rule holds only bills until the first high-VIX statement, on 1994-05-17. It held `CBOE-BXMD` on 108 of the 262 scheduled statement days in the span, 1.16% of all periods.

## The result

**Verdict: `rejected`.** One gate fails: the deflated Sharpe ratio is 0.927 over the family's 10 trials, under the level of 0.95. The other gates pass. StepM rejects a zero alpha at a 10% family-wise error rate. After costs and UK tax, the monthly Sharpe ratio over bills beats the benchmark by 0.116 (one-sided p = 0.004 over 443 months). The record starts with four years in bills only, and its added statements earned less than the later ones. So its Sharpe ratio is below the parent's +0.50, and the longer sample does not make up for that.

| 1990 to 2026 | The rule, net | Bills |
| --- | --- | --- |
| Total | +277.5% | +178.0% |
| Return a year | +3.7% | +2.8% |
| Volatility | 1.9% | 0.2% |
| Sharpe ratio | +0.45 | |
| Max drawdown | −2.6% | 0.0% |

These figures are net of costs and before UK tax. Only the verdict's excess over bills is after UK tax.

- **Costs** took 8.6% of starting capital over the whole span.
- **Timing:** against `CBOE-BXMD` held at random times with the same exposure, the rule ranks at the 99.7th percentile (p = 0.004).
- **Factors:** the alpha after the Fama–French five factors and momentum is +0.73% a year (standard error 0.30%).
- **After the source (published 2019):** the mean excess is +0.0035% a period after 2019-12-31, against +0.0033% before. The edge held, on 25 statements.

### The four refutation tests

I computed the tables below from the daily returns in the backtest records and `cboe-indices`. Each mean is the excess over bills in bps for each statement, with its standard error. A net figure includes the cost of the exit, which the record books on the next day. The parent's write-up left that cost out, so its +30.2 bps is +27.9 bps here (#4221). The calendar gives the meeting of September 2003 two statement days (#2170), and the rule held neither. I leave both out.

| Test | Mean (SE) | Against | Refuted? |
| --- | --- | --- | --- |
| Held days, February 1994 to 2002-03-25, net (25) | +17.3 (17.0) | 0 | No |
| Days both rules hold from 2002-03-26, net (83) | +32.4 (12.5) | the parent's +27.9 (10.9) | No |
| Held high-VIX days, gross (108) | +32.3 (10.3) | skipped low-VIX days (154): +10.6 (5.9) | No |
| Held days after 2019, net (25) | +24.9 (22.5) | 0 | No |

**Did the thesis hold?** None of the four refutations happened, but the gates reject the unit. In each test, the difference has the sign that the thesis gives, and none of the four reaches two standard errors:

- **The new years are weak evidence.** The mean of +17.3 bps from 1994 to March 2002 is one standard error from zero. In the same years, the skipped low-VIX days did as well: +16.3 bps gross (standard error 9.9, 41 days). So the VIX filter added nothing in the only span that the parent had not seen.
- **The higher strike adds +4.5 bps a statement** over the parent (standard error 2.8). That is about what its higher beta to stocks gives.
- **High-VIX days beat low-VIX days by 21.7 bps** over the whole span (standard error 11.9).

| Span | Held statements | Mean net (SE) | Skipped statements | Mean gross (SE) |
| --- | --- | --- | --- | --- |
| 1994 to March 2002 | 25 | +17.3 (17.0) | 41 | +16.3 (9.9) |
| March 2002 to March 2011 | 35 | +37.3 (17.7) | 36 | +26.2 (14.6) |
| April 2011 to 2015 | 16 | +59.2 (35.9) | 22 | +1.4 (16.0) |
| 2016 to 2019 | 7 | −26.0 (28.8) | 25 | +0.2 (7.4) |
| 2020 to 2026 | 25 | +24.9 (22.5) | 30 | −0.3 (16.1) |

### What it does not fix

- **Five days still carry much of the gain.** Without its five best days, the mean net excess falls from +29.0 to +14.2 bps (standard error 8.2). The best are 2011-08-09 (+472 bps), 2008-03-18 (+422) and 2022-05-04 (+289). The worst is 1997-11-12 (−192).
- **It is mostly the stock market.** On the held days `SPY` gained +33.0 bps over bills (standard error 11.7), and the rule's return has a correlation of 0.97 with it. With `CBOE-BXMD`'s beta on other days (0.81), +5.6 bps a statement is left (standard error 2.6). With its beta on the held days (0.86), +3.9 bps is left (standard error 2.5). Both are before costs, which take 3.3 bps a statement. So little or nothing is left for the seller of the call after costs.
- **It is not a second source of return.** Its daily excess has a correlation of 0.98 with the parent's from 2002. A pool that holds both holds one bet twice.

**The paper on the parent agrees.** [The paper](../../papers/buy-write-pre-fomc-high-vix/README.md) (#4213) merged after I wrote this thesis and ran this test. As a diagnostic, it ran the parent's rule on `CBOE-BXMD`, and the harness rejected that too, with a DSR of 0.924. It also finds that the parent's verdict needs neither the VIX filter nor the sold call.

**The rest of the family.** I reran all 10 trials. No other member's verdict changed. The parent is still `paper trade`, with a DSR of 0.978. `pre-fomc-drift-hourly` (0.999) and `pre-fomc-drift-overlay` (0.957) are still `candidate`. The DSRs rose a little with the tenth trial, because the trials' Sharpe ratios now spread less.

## What it had to do without

- **Costs before 2008.** `CBOE-BXMD`'s spread and roll cost are means of 2008 to 2026, applied back to 1986. Option spreads were wider in the 1990s, so the new years look better than they were.
- **Live index values for the early years.** Cboe back-tested the values from before the index's launch.
- **An exit before the statement.** The index has one close a day, so the rule holds through the reaction to the statement. Intraday option quotes are under `wanted`.
- **Other scheduled releases.** The source's abstract also names payrolls, ISM and GDP. The calendar shows a payroll or GDP release only from 00:00 New York time on the day before, and a Cboe bar is stamped 00:00 UTC, 5 hours earlier. So a rule on a `CBOE-` ticker cannot see them in time (#4101).

## Literature

This draw opens no new literature issue. `docs/literature/pre-fomc-drift.md` covers Lucca and Moench (2015), `docs/literature/variance-risk-premiums.md` covers Carr and Wu (2009), and issue #2633 tracks Hu, Pan, Wang and Zhu (2022).
