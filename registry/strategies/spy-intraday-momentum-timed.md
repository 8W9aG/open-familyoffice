# SPY intraday momentum, its signal re-timed to the acting bar

A revision of `spy-intraday-momentum` for #1260. `spy-intraday-momentum` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** SPY's first-hour move predicts its last half-hour, and the first test read its signal one bar too early.
- **Rule:** Hold SPY from 15:30 to 16:00, long or short by the sign of the return from the previous close to 10:30, else bills.
- **Result:** Sharpe -0.48 against SPY's +0.39 from 2000 to 2026, with a drawdown of 40% against 56%; rejected.

## What failed in `spy-intraday-momentum`

#1235 made `clock` read the start of the bar that a rule acts on, and the order fills at that bar's close. At the 14:30 decision, the bars closed are 09:30 to 13:30, so `lag(price, 5)` reads the previous day's last bar, the 15:30 to 16:00 half-hour, not the first bar of the day. With `first_bar: 4`, four bars back from the 13:30 bar is the 09:30 bar, so `return(lag(price, first_bar), one)` is the return from the previous close to 10:30, the paper's first-bar signal on Yahoo's hourly bars.

## The claim

With the first-bar signal read from the right bar, the rule trades SPY's last half-hour in the direction the morning set, and earns more than SPY bought and held after costs.

## The mechanism

Gao, Han, Li and Zhou (2018) find that the return from the previous close to the first half-hour predicts the last half-hour, from hedgers of leveraged ETFs and options and from late informed trading. Reviewed in `docs/literature/market-intraday-momentum.md`.

## The exact rule

`spy-intraday-momentum`'s rule with one value changed: `first_bar: 4` in place of 5. Hold SPY long or short from 15:30 to 16:00 by the sign of the signal, and cash otherwise. `family: spy-intraday-momentum`.

## The result expected, and what refutes it

Expected: a positive mean return before costs on the held hours, and a mean excess over the benchmark after costs.

Refuted if the mean excess over SPY bought and held after costs is at or below zero, or the deflated Sharpe ratio over the family's trials is below the harness's level. Yahoo keeps about two years of hourly bars, so the test has little power.

## The result

The test: `scripts/backtest.py spy-intraday-momentum-timed`, on Yahoo's hourly bars from 2024-01-04 to 2026-12-01 (5,071 periods), on the fixed feed and clock (#1229, #1235), with idle cash at the three-month bill rate. Tax isn't applied, because the tax rules here don't cover shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.105 against the level 0.95, over its family's 4 trials (#1217). StepM doesn't reject a zero alpha, and the mean excess over the benchmark is −0.000107 a period.

| Metric | Strategy, net | SPY |
| --- | --- | --- |
| Total | −3.0% | +61.7% |
| A year | −1.1% | +18.0% |
| Volatility | 3.5% | 15.5% |
| Sharpe ratio | −0.29 | +1.14 |
| Max drawdown | −5.6% | −19.2% |

The book was in the market 14.2% of the hours. Costs came to 8.6% of capital. Costs took 151% of the Sharpe ratio before costs, so the return before costs was positive.

**The thesis did not hold.** Both refutations apply: the mean excess after costs is below zero, and the DSR is under the level. `spy-intraday-momentum`, on the same feed, made +3.5% net, a DSR of 0.65. Read from the right bar, the signal did worse than the original, which read the previous day's last half-hour on the same fixed feed: −3.0% net against +3.5%. So the original's small edge owed nothing to the paper's first-bar signal. This agrees with `spy-intraday-momentum-confirm-timed` (#1270), whose re-timed signal also did worse than its original. Two years or so of hourly bars give the test little power either way.
