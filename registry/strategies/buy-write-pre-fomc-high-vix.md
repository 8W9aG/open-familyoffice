# Buy-writing on the S&P 500 into FOMC statements when VIX is above its 20-day mean

Draw `draw-1225011341`: a revise draw for `put-write-pre-fomc` (daily, options). It is the ninth trial in the `pre-fomc-drift` family, and `put-write-pre-fomc` stays published unchanged. I commit this thesis before any test.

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
