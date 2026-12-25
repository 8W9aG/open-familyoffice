# Intraday momentum in bitcoin and ether, on the UTC day, its signal re-timed to the acting bar

A revision of `crypto-intraday-momentum` for #1260. `crypto-intraday-momentum` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Read from the right bar, the first UTC hour predicts the last UTC hour in bitcoin and ether, and the rule beats holding both.
- **Rule:** Hold BTC-USD and ETH-USD long or short from 23:00 to 24:00 UTC in the direction of the 00:00 to 01:00 return, else bills.
- **Result:** Sharpe -16.25 against the benchmark's +0.94 from 2015 to 2026, with a drawdown of 100% against 91%; rejected.

## What failed in `crypto-intraday-momentum`

#1235 made `clock` read the start of the bar that a rule acts on, and the order fills at that bar's close. At the 22:00 UTC decision, the newest closed bar is 21:00, so `lag(price, 22)` ends at 00:00 and reads the 23:00 to 24:00 hour of the day before. With `first: 21`, it ends at 01:00, so the signal is the 00:00 to 01:00 UTC return that the write-up names.

## The claim

With the first-hour signal read from the right bar, the rule trades bitcoin's and ether's last UTC hour in the direction their first hour set, and earns more than the two held long after costs.

## The mechanism

Shen, Urquhart and Wang (2022) find that bitcoin's first half-hour predicts its last half-hour of the day.

## The exact rule

`crypto-intraday-momentum`'s rule with one value changed: `first: 21` in place of 22. Hold each coin long or short from 23:00 to 24:00 UTC, and bills otherwise. `family: crypto-intraday-momentum`.

## The result expected, and what refutes it

Expected: a positive mean return before costs on the held hours, and a mean excess over the benchmark after costs.

Refuted if the mean excess over 1/N of the two held long after costs is at or below zero, or the deflated Sharpe ratio over the family's trials is below the harness's level. Yahoo keeps about two years of hourly bars, so the test has little power.

## The result

The test: `scripts/backtest.py crypto-intraday-momentum-timed`, on Yahoo's hourly bars from 2024-12-03 to 2026-12-02 (17,470 periods), on the fixed feed and clock (#1229, #1235), with idle cash at the three-month bill rate. Tax isn't applied, because the tax rules here don't cover shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over its family's 3 trials (#1217). StepM doesn't reject a zero alpha, and the mean excess over the benchmark is −0.000051 a period.

| Metric | Strategy, net | 1/N of BTC-USD and ETH-USD |
| --- | --- | --- |
| Total | −71.0% | −45.6% |
| A year | −46.2% | −26.3% |
| Volatility | 7.9% | 51.6% |
| Sharpe ratio | −7.76 | −0.33 |
| Max drawdown | −71.1% | −61.4% |

The book was in the market 4.2% of the hours. Costs came to 76.1% of capital. The harness reports that the return before costs isn't positive, so the costs take all of the Sharpe ratio.

**The thesis did not hold.** Both refutations apply: the mean excess after costs is below zero, and the DSR is under the level. `crypto-intraday-momentum`, on the same feed, made −73.0% net. The signal has no edge before costs, read from either hour. The coins' spreads are range-estimated (#1175), so the size of the loss says more about the cost model than the rule. Its DSR counts 3 trials: `crypto-intraday-momentum-ny-timed` was run after it (#1275). Two years or so of hourly bars give the test little power either way.
