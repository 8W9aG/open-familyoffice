# Equity ETF rest-of-day intraday momentum, its signal re-timed to the acting bar

A revision of `etf-rod-intraday-momentum` for #1260. `etf-rod-intraday-momentum` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** With the window read from the right bar, the day's move predicts the last half-hour, and the rule beats bills after costs.
- **Rule:** From 15:30 to 16:00 New York time, hold VNQ, SMH and SPYD long or short by the sign of the return since the last close, else bills.
- **Result:** Sharpe -17.23 and -98.9% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

## What failed in `etf-rod-intraday-momentum`

#1235 made `clock` read the start of the bar that a rule acts on, and the order fills at that bar's close. At the 14:30 decision, the newest closed bar is 13:30, which closes at 14:30. `return(price, 6)` then reads from the previous day's 15:30 close to 14:30, which starts half an hour before the previous close. With `rod_bars: 5`, the window is the previous 16:00 close to 14:30. The paper's window runs to 15:30, which closes after the decision, so the hour from 14:30 to 15:30 is left out.

## The claim

With the rest-of-day signal read from the bars closed at the decision, the rule trades the last half-hour of VNQ, SMH and SPYD in the direction of their day so far, and earns more than bills after costs.

## The mechanism

Baltussen, Da, Lammers and Martens (2021) find that the return from the previous close to the last half-hour predicts the last half-hour, across many futures markets, from the hedging of short gamma.

## The exact rule

`etf-rod-intraday-momentum`'s rule with one value changed: `rod_bars: 5` in place of 6. `family: etf-rod-intraday-momentum`.

## The result expected, and what refutes it

Expected: a positive mean return before costs on the held hours, and a mean excess over the benchmark after costs.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio over the family's trials is below the harness's level. Yahoo keeps about two years of hourly bars, so the test has little power.

## The result

The test: `scripts/backtest.py etf-rod-intraday-momentum-timed`, on Yahoo's hourly bars from 2024-01-04 to 2026-12-01 (5,072 periods), on the fixed feed and clock (#1229, #1235), with idle cash at the three-month bill rate. Tax isn't applied, because the tax rules here don't cover shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over its family's 2 trials (#1217). StepM doesn't reject a zero alpha, and the mean excess over the benchmark is −0.000199 a period.

| Metric | Strategy, net | Cash |
| --- | --- | --- |
| Total | −58.7% | +13.4% |
| A year | −26.2% | +4.4% |
| Volatility | 3.5% | 0.3% |
| Sharpe ratio | −8.57 | +16.41 |
| Max drawdown | −59.3% | 0.0% |

The book was in the market 14.2% of the hours. Costs came to 66.5% of capital. The harness reports that the return before costs isn't positive, so the costs take all of the Sharpe ratio.

**The thesis did not hold.** Both refutations apply: the mean excess after costs is below zero, and the DSR is under the level. `etf-rod-intraday-momentum`, on the same feed, made −58.0% net. The signal has no edge before costs, read from either window. SMH and VNQ have no quoted spread, so their costs come from the range estimate, which overstates them on hourly bars. The sign before costs is what refutes the thesis. Two years or so of hourly bars give the test little power either way.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -99.07% | -98.94% |
| Sharpe ratio, net | -17.219 | -17.228 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 97.9% | 97.9% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
