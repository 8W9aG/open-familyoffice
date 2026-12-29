# The pound in the hour before the month-end London fix, on the sign of SPY's month

## In brief

- **Claim:** Before the month-end London fix, GBPUSD rises when SPY is up for the month, and falls when SPY is down.
- **Rule:** On the month's last weekday, hold GBPUSD from 15:00 to 16:00 London time on SPY's month-to-date sign, else bills.
- **Result:** +2.7% a year vs bills' +1.8% (2003–2026), Sharpe +0.84, max drawdown −2.2%, pool candidate pass; rejected.

## The claim

On the month's last weekday, GBPUSD moves in the hour before the London 4 p.m. fix in the direction of SPY's month-to-date return. A position in GBPUSD from 15:00 to 16:00 London time on that day, long when SPY is up for the month to the day before and short when SPY is down, earns more than its two fills cost.

## What failed before, and what this trial changes

This unit is the sixth trial in the family of `usd-european-fix-reversal` (#1217). All five earlier members are rejected:

- `usd-european-fix-reversal` and `usd-fix-reversal-euro-pound` held a fixed side in two windows on every weekday. Four fills a day took all their capital.
- `usd-fix-reversal-month-end` kept the same fixed sides on the month's last weekday only. Its move before costs was below zero.
- `month-end-fix-move-fade` faded each pair's own move after the fix. It earned 3.8 bp a month before costs (t = 1.8), and costs took 2.7 bp.
- `month-end-fix-equity-hedge-hour` (#4767) held EURUSD and GBPUSD from 15:00 to 16:00 London time on the month's last weekday, on the sign of SPY minus EFA in each pair's currency. It lost 2.7 bp a month before costs.

**This idea carries hindsight.** It comes from a post-test check on the same 2003–2026 Dukascopy bars after `month-end-fix-equity-hedge-hour` failed (#4768). That check looked at SPY's sign alone, the SPY–EFA gap in dollars, and an always-long rule. On those 282 month-ends, GBPUSD on the sign of SPY's month earned +8.6 bp before costs (t = 5.1), and +8.1 bp after 2012 (t = 4.1). Always long GBPUSD earned +5.9 bp (t = 3.5). The pattern also matches Serfaty (2026, `docs/literature/costs-first-locked-rules.md`), who found a profit factor of 2.15 (t = 3.7) on 165 GBPUSD trades from 2013 to 2026, while EURUSD failed (t = 0.45).

Because the full history up to 2026-12-28 was already seen, this trial is **not** out-of-sample evidence. It joins `usd-european-fix-reversal` so the family DSR counts this look. It also sets `source.sample_end: 2026-12-28` so only later month-ends count as out of sample.

## The mechanism

UK and global funds that hold US equities hedge part of their dollar exposure at the month-end London 4 p.m. fix. When US equities rise over the month, those funds sell dollars for pounds at the fix. When US equities fall, they buy dollars back. Dealers anticipate that order flow and move the rate in the hour before the fix.

Reasons for caution:

- **Hindsight selection.** Dropping EURUSD and dropping EFA both came from looking at the same 2003–2026 sample and at Serfaty (2026).
- **Always-long overlap.** Always long GBPUSD before the month-end fix earned +5.9 bp before costs in the same check, which is most of the +8.6 bp effect. Part of the gain may be a generic pound month-end bid rather than equity-hedge sign switching.
- **Rare exposure.** One hour a month is 0.19% mean gross exposure, far below the harness's 1% standalone floor (`verdict.MIN_EXPOSURE`).

## The sources

- Serfaty, S. (2026). *Costs First: A Locked-Rule Test of 179 Publicly Circulated Short-Horizon Trading Rules* (`docs/literature/costs-first-locked-rules.md`). Reports GBPUSD month-end fix on the S&P 500's month-to-date sign (2013–2026, 165 trades, profit factor 2.15, t = 3.7), with EURUSD failing (t = 0.45) and always-long earning 5.5 vs 7.5 bp.
- Melvin, M. and Prins, J. (2015). Equity hedging and exchange rates at the London 4 p.m. fix. *Journal of Financial Markets* 22: 50–72.
- Issue #4768 and `registry/strategies/month-end-fix-equity-hedge-hour.md` (hindsight check on 2003–2026 Dukascopy bars, 2026-12-28).

## The exact rule

- Tickers: `GBPUSD`, Dukascopy hourly mid bars from 2003. `SPY` is read, not traded, from Alpha Vantage hourly bars.
- Horizon: hourly.
- Score: `difference(ticker(SPY), period_first(ticker(SPY), month))`. Positive when SPY's latest close is above its close at the month's first bar, negative when below.
- When: `month_end(weekdays) <= $last and clock(Europe/London) >= $from and clock(Europe/London) < $to` with `month: 1`, `last: 1`, `from: 14`, `to: 15`. The rule acts at 14:00 London time, fills at 15:00, and closes at 16:00.
- Sizing: `weights: equal`, `side: sign` (100% long or short GBPUSD for that hour, bills at all other times).
- Benchmark: `cash` (three-month Treasury bills).
- Source date: `sample_end: 2026-12-28`.

## The result expected, and what refutes it

Expected: roughly +6 to +7 bp per active hour over bills after ~1.5 to 2 bp of costs, matching the hindsight check. Because mean gross exposure is ~0.19% (under the 1% floor), the standalone verdict must be `rejected` regardless of DSR.

Refuted: a net in-market return that is not positive, or future out-of-sample month-ends after 2026-12-28 that do not beat cash after costs.

## The test

`uv run python scripts/backtest.py month-end-fix-gbp-spy-hour --verbose`, on Dukascopy's hourly `GBPUSD` mid bars and Alpha Vantage's hourly `SPY` bars from 2003-05-04 to 2026-12-28 (147,662 periods). Idle cash earned the three-month bill rate, a held position earned or paid its carry, and each fill paid half the bar's quoted spread (or 1 bp, whichever is wider) plus IBKR's spot-FX commission. The unit ran once, and the rule did not change after the thesis. The record is `backtests/month-end-fix-gbp-spy-hour.json`.

## The result

**Verdict label: rejected.** The deflated Sharpe ratio is 0.005 against the level 0.95 over the family's 6 trials. StepM does not reject zero alpha, the monthly Sharpe gap over bills has one-sided p = 0.1838 (above 0.10), and mean gross exposure is 0.19% (below the 1% floor). The separate `pool candidate` check passes (283 in-market periods, null p = 0.001, in-market return +0.070%, in-market PSR 1.000).

| Metric | This trial, net | Bills |
| --- | --- | --- |
| Total | +85.9% | +52.6% |
| A year | +2.7% | +1.8% |
| Volatility | 1.0% | 0.1% |
| Sharpe ratio over bills | +0.84 | n/a |
| Sortino ratio | +1.53 | n/a |
| Max drawdown | −2.2% | 0.0% |
| Costs, share of capital | 5.7% | |

- **Exposure and costs:** turnover 0.4% a rebalance, mean gross exposure 0.19%, time in market 0.19%, capital efficiency +437.9%, DSR 0.005.
- **Signal before costs (283 active hours, over bills):** mean gross return +8.51 bp a trade (sd 28.00 bp), hit rate 66.8%, t = +5.11. Mean round-trip cost is 1.49 bp. Net return is +7.01 bp a trade (sd 27.99 bp), hit rate 64.0%, t = +4.22.
- **After the source:** 0 periods end after `2026-12-28`, so the check is too short to judge (under 36 periods).
- **The family:** It now counts 6 trials. All five earlier members were rejudged from cache, and all stay rejected.

## What the harness can say about a one-hour-a-month trade

This strategy holds a position for 283 of 147,662 hourly bars (0.19% of the sample). Checking each gate shows both what the harness measures cleanly and where rare trades behave oddly:

- **Standalone `position` check (`fail`):** `MIN_EXPOSURE` is 1.00%, so a 0.19%-exposure rule fails unconditionally. No 1-hour-a-month hourly strategy can become a standalone `candidate` or `paper trade` under `PROTOCOL_VERSION = 18`.
- **Single-trial PSR vs family `DSR` (`0.005`):** Over all 147,662 hourly excess returns, 99.62% are exact zeros (skew +25.57, raw kurtosis 3,833.4). Single-trial PSR on all hours is 0.999979, matching in-market PSR (0.999998). Yet family DSR drops to 0.0045 for two reasons. First, diluting 283 active hours across 147,662 bars shrinks the per-period Sharpe from +0.251 (in market) to +0.0106 (all hours). Second, the family contains two daily-trading losers (`usd-european-fix-reversal` at −0.0223 and `usd-fix-reversal-euro-pound` at −0.0218 per hour). Those losers widen the family's cross-trial Sharpe SD to 0.0129, pushing `E[max SR]` to +0.0168, above this rule's diluted +0.0106. Even across the four month-end trials alone (SD 0.0085), `E[max SR]` is +0.0090 and DSR is 0.75 (under 0.95).
- **Monthly Sharpe gap (`fail`) and `StepM` (`fail`):** Collapsing each month's ~520 hours into one monthly return removes the zero-padding, giving a monthly Sharpe gap of +0.1912 over 284 months (one-sided p = 0.1838 > 0.10). StepM on the hourly alphas also does not reject zero at 10% FWER.
- **`pool candidate` (`pass`) and its blind spots:** `in_market.py` strips idle hours, moves each exit cost onto the active hour, and evaluates only the 283 trades (null p = 0.001, in-market return +0.070%, in-market PSR 1.000). It passes. However, `pool candidate` uses single-trial `in-market PSR` rather than a family-deflated DSR, and does not gate on `source.sample_end`. As a result, a hindsight-selected rare trade that fails DSR, StepM, monthly Sharpe gap, and `position` still qualifies for a shared pool. Only month-ends after `2026-12-28` can test whether the edge holds out of sample.

## What it had to do without

- **Out-of-sample month-ends.** Every bar up to `2026-12-28` was already seen in #4768, so zero periods are out of sample yet.
- **Minute bars.** The hourly bar cannot separate the last 15 minutes before the 16:00 London fix from the rest of the hour.
- **An exchange holiday calendar.** `month_end(weekdays)` counts a bank holiday as a weekday.
