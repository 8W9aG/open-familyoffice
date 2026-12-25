# Buy-writing on the S&P 500 into FOMC statements when VIX is above its 20-day mean

Draw `draw-1225011341`: a revise draw for `put-write-pre-fomc` (daily, options). It is the ninth trial in the `pre-fomc-drift` family, and `put-write-pre-fomc` stays published unchanged. I commit this thesis before any test.

## In brief

- **Claim:** Selling an at-the-money S&P 500 call into scheduled FOMC statements only when VIX is above its 20-day mean earns more than bills.
- **Rule:** Hold `CBOE-BXM` from the close before each scheduled FOMC statement to the close on its day when `fred.VIXCLS` exceeds its 20-day mean, else bills.
- **Result:** Return of +2.7% a year against bills' +1.8% from 2002 to 2026, with a drawdown of 1.6%; rejected.

## The claim

Hold `CBOE-BXM` from the close on the eve of a scheduled FOMC statement to the close on its day. (`CBOE-BXM` holds the S&P 500 and sells a one-month at-the-money call each month.) Enter only when the last known VIX close (`fred.VIXCLS`) is above its 20-trading-day mean. Hold three-month Treasury bills at all other times. This earns more than bills after costs and UK tax.

This revision fixes two faults in `put-write-pre-fomc`:

- **Short history.** `CBOE-PUT` starts on 2007-01-03, so `put-write-pre-fomc` tested only 159 statements and missed 103 of the 137 statements from 1994 to March 2011. Its deflated Sharpe ratio over 8 trials fell to 0.926, below the 0.95 gate. By put-call parity, `CBOE-BXM` has the same payoff profile as `CBOE-PUT`, and its history starts in June 1986.
- **Unconditional entry.** `put-write-pre-fomc` held `CBOE-PUT` on every scheduled statement day. It earned `SPY`'s drift at about half the size and no extra option premium above `SPY`'s beta. Its largest gains came on high-stress meetings such as 2008-03-18 and 2011-08-09. Filtering for an elevated VIX drops calm meetings where implied volatility has not built up.

## The mechanism

Two effects act together on high-uncertainty FOMC days.

- **Heightened-uncertainty drift.** Hu, Pan, Wang, and Zhu (2022) argue that pre-announcement equity returns pay a premium for heightened uncertainty. They use the VIX as the gauge of impact uncertainty. When the VIX rises above its recent mean ahead of a scheduled statement, investors demand a larger return for bearing uncertainty into the release. A covered call gains when the index rises.
- **Option implied-volatility drop.** When uncertainty builds ahead of an FOMC statement, option buyers pay extra for short-term protection. Once the statement comes out, that uncertainty resolves and implied volatility should fall. The call seller keeps that drop.

The counterparty is the investor who buys protection or reduces equity exposure when uncertainty builds before a scheduled meeting.

The case against this rule has three parts. First, cutting out low-VIX meetings halves the number of events, which reduces statistical power. Second, `CBOE-BXM` rolls its short call on the third Friday of each month. On many statement days, the call is no longer at the money or has little time value left. Third, copying `CBOE-BXM` costs 4.4 bps per spread versus 3.4 bps for `CBOE-PUT`. A sold call also caps upside on sharp crisis rebounds while keeping full downside exposure.

## The sources

- Hu, G. X., Pan, J., Wang, J., and Zhu, H. (2022). Premium for heightened uncertainty: Explaining pre-announcement market returns. *Journal of Financial Economics* 145(3), 909–936. Working paper: NBER Working Paper 25817, May 2019. Open literature issue #2633 tracks its review. I did not read the full paper. The spec sets `published: 2019` and leaves `sample_end` unset, matching `metals-fomc-statement-high-vix`.
- Lucca, D. O. and Moench, E. (2015). The Pre-FOMC Announcement Drift. *Journal of Finance* 70(1), 329–371. Its review is `docs/literature/pre-fomc-drift.md`. Its intraday sample ends on 2011-03-31, and the journal version came out in 2015. It studies stock indices, Treasuries, and money-market futures, not option selling.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It documents the S&P 500 variance risk premium from 1996 to 2003, not announcement-day returns.

**Hindsight.** I read the full results of `put-write-pre-fomc` and the summary of `pre-fomc-drift` before writing this thesis. `put-write-pre-fomc` noted that its two largest gains came on crisis meetings (2011-08-09 and 2008-03-18) and that `CBOE-PUT` missed 1994 to 2006. Because this revision uses that knowledge, it joins the `pre-fomc-drift` family as trial 9 so the deflated Sharpe ratio counts all 9 trials.

## What the dependency graph says

`CBOE-BXM` has no report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` (from the build as of 2020-01-01) names no `CBOE-BXM` edge. This thesis uses no dependency-graph edge.

## The exact rule

- **Ticker:** `CBOE-BXM`. **Benchmark:** cash (three-month Treasury bills, `fred.DTB3`).
- **Datasets:** `macro-calendar` (`fomc.statement`, `field: statement`) and `fred` (`VIXCLS`).
- **Condition (`when`):** Hold `CBOE-BXM` when all three conditions hold at the bar's timestamp:
  1. A scheduled FOMC statement (`field: statement`) falls within the next `lead_hours` (48 hours).
  2. No scheduled FOMC statement (`field: statement`) falls within the next `near_hours` (24 hours). This matches `put-write-pre-fomc`'s fix for Cboe's 00:00 UTC bar timestamp (#4101). The rule enters at the close on the eve of each scheduled statement from 1994 onward and exits at the close on the statement day.
  3. The last known `fred.VIXCLS` close is strictly above its trailing `vix_window` (20-trading-day) mean.
- **Otherwise:** Hold three-month Treasury bills.
- **Parameters:** `lead_hours: 48`, `near_hours: 24`, `vix_window: 20`. The window bounds come from `put-write-pre-fomc`, and `vix_window: 20` is one trading month (matching `metals-fomc-statement-high-vix`). I will tune no parameter.

## The result expected, and what refutes it

Expected: roughly 260 scheduled FOMC statements from 1994 to 2026, with about 100 to 130 meeting the elevated-VIX filter. If the heightened-uncertainty mechanism holds, mean net excess return per held statement day should exceed `put-write-pre-fomc`'s +14 bps, reaching +20 to +35 bps. That would give a net Sharpe ratio of +0.4 to +0.7 over bills. Even with the longer 1994–2026 sample, cutting the event count roughly in half leaves modest statistical power, so `rejected` remains possible if post-2019 returns decay.

Refuted if any of these holds:

- The mean net return over bills on held statement days is at or below 0.
- The mean net return over bills on held (high-VIX) statement days is at or below the mean on skipped (low-VIX) statement days.
- The net return over bills after 2019 (the working-paper publication year of Hu, Pan, Wang, and Zhu) is at or below 0.

## The test

`uv run python scripts/backtest.py buy-write-pre-fomc-high-vix --family` ran on 2026-12-25. It tested `CBOE-BXM` on daily bars from 2002-03-26 to 2026-12-24 (6,226 periods), with option replication roll costs, spread, and UK tax. The rule held `CBOE-BXM` on 83 of the 197 scheduled FOMC statement days in that span (1.33% of all trading days). It held three-month Treasury bills otherwise.

## The result

**Verdict: `paper trade`.** Every gate passes. The deflated Sharpe ratio is 0.977 over the family's 9 trials (gate 0.95). StepM rejects a zero alpha at a 10% family-wise error rate. After costs and UK tax, the monthly Sharpe ratio over bills beats the benchmark by 0.140 (one-sided p = 0.0010 over 298 months). The strategy also qualifies for the shared pool (83 in-market periods, exposure-null p = 0.003, in-market PSR 0.993).

| 2002 to 2026 | The rule, net | Bills |
| --- | --- | --- |
| Total | +94.7% | +55.1% |
| Return a year | +2.7% | +1.8% |
| Volatility | 1.9% | 0.2% |
| Sharpe ratio | +0.50 | |
| Max drawdown | −1.6% | 0.0% |

These figures are net of costs and before UK tax. The excess gate checks returns after UK tax.

- **Costs** took 5.2% of starting capital over the 25 years, or 5% of the pre-cost Sharpe ratio.
- **Timing:** against `CBOE-BXM` held at random times with the same 1.33% exposure, the rule ranks at the 99.8th percentile (p = 0.003).
- **Factors:** the alpha after the Fama–French five factors and momentum is +0.83% a year (standard error 0.36%).
- **After the source (Hu, Pan, Wang, and Zhu, published 2019):** over the 1,754 periods after 2019-12-31, mean excess return is +0.0038% a day. Before 2020, it was +0.0037% a day. The edge held after publication.

### High-VIX versus low-VIX FOMC days

I computed the event breakdown below from the daily returns in the backtest records and `cboe-indices/BXM`. Each mean is excess over bills in bps per day, with its standard error.

| Group (2002-03-26 to 2026-12-24) | Days | Mean excess (SE) | Positive |
| --- | --- | --- | --- |
| Held high-VIX FOMC days (net) | 83 | +30.2 (10.9) | 53 / 83 |
| Held high-VIX FOMC days (`CBOE-BXM` gross) | 83 | +32.5 (10.9) | 53 / 83 |
| Skipped low-VIX FOMC days (`CBOE-BXM` gross) | 114 | +5.9 (4.4) | 63 / 114 |
| All non-FOMC days (`CBOE-BXM` gross) | 6,029 | +1.5 (1.1) | 3,559 / 6,029 |

By subperiod on the 83 held high-VIX FOMC days (net of costs):

| Span | Held statements | Mean net excess (SE) | Positive |
| --- | --- | --- | --- |
| 2002 to March 2011 | 35 | +30.5 (15.1) | 23 / 35 |
| April 2011 to 2015 | 16 | +55.9 (34.3) | 11 / 16 |
| 2016 to 2019 | 7 | −24.4 (26.3) | 4 / 7 |
| 2020 to 2026 | 25 | +28.6 (17.8) | 15 / 25 |

**Did the thesis hold?** Yes. None of the three refutations happened.

- Held high-VIX statement days averaged +30.2 bps net (standard error 10.9 bps, median +13.1 bps), well above zero.
- Held high-VIX statement days beat skipped low-VIX statement days by more than 26 bps gross (+32.5 bps versus +5.9 bps). In 2020 to 2026, held high-VIX days averaged +28.6 bps net (25 events) while skipped low-VIX days averaged +3.4 bps gross (30 events).
- The excess after 2019 stayed positive and matched the pre-2020 pace.

**Caveats on the result.**

- **Equity drift still carries most of the gain.** On those 83 high-VIX statement days, `SPY` gained +37.5 bps over bills (standard error 13.6 bps). Using `CBOE-BXM`'s non-FOMC beta to `SPY` (0.66), the residual option alpha is +7.5 bps per event (standard error 4.0 bps). Using the held-day beta (0.76), it is +4.0 bps (standard error 3.8 bps). Both are positive, unlike `put-write-pre-fomc`'s −0.4 bps, but neither clears a 5% test alone.
- **Top events carry a large share.** Five crisis or tightening meetings produced the largest gains: 2011-08-09 (+472 bps), 2008-03-18 (+389 bps), 2022-05-04 (+262 bps), 2014-12-17 (+202 bps), and 2022-03-16 (+180 bps). Dropping those five lowers the mean net excess from +30.2 bps to +12.8 bps (standard error 7.6 bps).
- **Small standalone return.** Because the rule stays in bills on 98.7% of days, it adds +0.94% a year over bills. Its small drawdown (−1.6%, worst single event 2018-12-19 at −155 bps) reflects low exposure, not low per-event risk. Its role is as a low-beta sleeve in the shared pool.

**The rest of the family.** Rerolling all 9 trials updated every family record. Seven other members kept their verdicts, including `put-write-pre-fomc` (still `rejected`, DSR 0.927) and `pre-fomc-drift-hourly` (still `candidate`, DSR 0.999). `pre-fomc-drift-overlay` moved from `rejected` to `candidate` (DSR 0.945 to 0.954 on updated `SPY` and `IVV` bars through 2026-12-24), and its write-up now carries a dated note.

### A note from the paper, 2026-12-25 (#4213)

[The paper](../../papers/buy-write-pre-fomc-high-vix/README.md) took the rule apart. It corrects four statements on this page. The record and the verdict don't change.

- **The filter is not needed for the verdict.** On the harness, the rule with no VIX condition is also `paper trade` (DSR 0.963 against 0.977). So the pass is not evidence for the thesis. The low-VIX days alone would not pass (DSR 0.365), so the filter did select the better days in this span.
- **`CBOE-BXM`'s daily file starts on 2002-03-22, not in June 1986.** That is the start of `CBOE-BXMD`, the 30-delta index. On `CBOE-BXMD`, the high-VIX days beat the low-VIX days by 4.5 bps from 1994 to March 2002 (standard error 19.7), against 27.2 bps in the record's span.
- **The VIX that the rule reads is from two trading days before the eve.** The bar is stamped 00:00 UTC, and FRED's VIX is known two days after its date. With the eve's own VIX, the gap between the groups is 21.8 bps, not 26.6.
- **The net mean of +30.2 bps pays for the entry and not for the exit.** After both, it is +27.9 bps (#4221). Without the five best days it is +10.6 bps, not +12.8.

The calendar also gives the meeting of September 2003 two statement days (#2170), so the rule skipped it. The 114 low-VIX days above include one of the two.

### The verdict is now "rejected", 2026-12-26

**The verdict is now "rejected", not "paper trade".** `buy-write-fomc-week-high-vix` (`draw-1225172533`) is the family's eleventh trial. It keeps this rule's entry and holds for three days more, and its Sharpe ratio is close to 0. So the trials' Sharpe ratios spread more, and the deflated Sharpe ratio of this rule goes from 0.978 over 10 trials to 0.924 over 11, under the level of 0.95. The rule's days, returns and other checks are the same. The text above gives the record before that trial.

## What it had to do without

- **1994 to March 2002.** Although `CBOE-BXM` starts in June 1986, its `spread` record starts on 2002-03-22 (the start of Alpha Vantage's historical options data). The harness therefore starts the test on 2002-03-26, leaving out roughly 65 scheduled FOMC statements from 1994 to early 2002.
- **An intraday close before the statement.** `CBOE-BXM` publishes one daily close, so the rule holds through the 14:00 ET statement reaction rather than exiting beforehand.
- **Direct option implied-volatility quotes.** The index reports only a daily level, so the rule cannot separate the option implied-volatility drop from equity drift directly.

## Literature

This draw opens no new literature issue. `docs/literature/pre-fomc-drift.md` covers Lucca and Moench (2015), `docs/literature/variance-risk-premiums.md` covers Carr and Wu (2009), and open issue #2633 already tracks Hu, Pan, Wang, and Zhu (2022).
