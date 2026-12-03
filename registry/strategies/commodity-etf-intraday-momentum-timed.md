# Intraday momentum in gold, silver and oil ETFs, its signal re-timed to the acting bar

A revision of `commodity-etf-intraday-momentum` for #1260. `commodity-etf-intraday-momentum` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Read from the right bar, the first-hour return predicts the last half hour in commodity ETFs.
- **Rule:** Each day, trade GLD, SLV and USO in the last half hour in the direction of their return from the previous close to 10:30, else bills.
- **Result:** Sharpe -8.06 against the equal-weight book's +0.79 from 2024 to 2026, with a drawdown of 44% against 39%; rejected.

## What failed in `commodity-etf-intraday-momentum`

#1235 made `clock` read the start of the bar that a rule acts on, and the order fills at that bar's close. At the 14:30 decision, the bars closed are 09:30 to 13:30, so `lag(price, 5)` reads the previous day's last bar. With `first_bar: 4`, the signal is each ETF's return from the previous close to 10:30.

## The claim

With the first-bar signal read from the right bar, the rule trades the last half-hour of GLD, SLV and USO in the direction their mornings set, and earns more than the three held long after costs.

## The mechanism

Gao, Han, Li and Zhou's market intraday momentum (2018), as in `spy-intraday-momentum`, carried to commodity ETFs, whose hedging flows also concentrate at the close.

## The exact rule

`commodity-etf-intraday-momentum`'s rule with one value changed: `first_bar: 4` in place of 5. `family: commodity-etf-intraday-momentum`.

## The result expected, and what refutes it

Expected: a positive mean return before costs on the held hours, and a mean excess over the benchmark after costs.

Refuted if the mean excess over 1/N of the three held long after costs is at or below zero, or the deflated Sharpe ratio over the family's trials is below the harness's level. Yahoo keeps about two years of hourly bars, so the test has little power.

## The result

The test: `scripts/backtest.py commodity-etf-intraday-momentum-timed`, on Yahoo's hourly bars from 2024-01-04 to 2026-12-01 (5,071 periods), on the fixed feed and clock (#1229, #1235), with idle cash at the three-month bill rate. Tax isn't applied, because the tax rules here don't cover shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over its family's 2 trials (#1217). StepM doesn't reject a zero alpha, and the mean excess over the benchmark is −0.000265 a period.

| Metric | Strategy, net | 1/N of GLD, SLV and USO |
| --- | --- | --- |
| Total | −43.6% | +90.6% |
| A year | −17.9% | +24.8% |
| Volatility | 3.0% | 27.7% |
| Sharpe ratio | −6.59 | +0.94 |
| Max drawdown | −43.8% | −39.2% |

The book was in the market 14.2% of the hours. Costs came to 51.7% of capital. The harness reports that the return before costs isn't positive, so the costs take all of the Sharpe ratio.

**The thesis did not hold.** Both refutations apply: the mean excess after costs is below zero, and the DSR is under the level. `commodity-etf-intraday-momentum`, on the same feed, made −41.0% net. The signal has no edge before costs, read from either bar. The costs are large because USO has no quoted spread, so the harness estimates it from the bars' ranges, which overstates it on hourly bars (`registry/README.md`, `spread`). The sign before costs is what refutes the thesis. Two years or so of hourly bars give the test little power either way.
