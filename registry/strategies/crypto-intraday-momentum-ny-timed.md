# Intraday momentum in bitcoin and ether on the New York session, its signal re-timed to the acting bar

A revision of `crypto-intraday-momentum-ny` for #1260. `crypto-intraday-momentum-ny` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Read from the right bar, the first New York hour predicts the 15:00 hour in bitcoin and ether, and the rule beats bills after costs.
- **Rule:** Hold BTC-USD and ETH-USD long or short from 15:00 to 16:00 New York time in the direction of the 09:00 to 10:00 return, else bills.
- **Result:** Sharpe -26.44 and -99.9% a year, against bills' +4.1% a year, from 2024 to 2026, with a drawdown of 100%; rejected.

## What failed in `crypto-intraday-momentum-ny`

#1235 made `clock` read the start of the bar that a rule acts on, and the order fills at that bar's close. At the 14:00 New York decision, the newest closed bar is 13:00, so `lag(price, 5)` ends at 09:00 and reads the 08:00 to 09:00 hour. With `first: 4`, it ends at 10:00, so the signal is the 09:00 to 10:00 New York return that the write-up names.

## The claim

With the first-hour signal read from the right bar, the rule trades bitcoin's and ether's 15:00 to 16:00 New York hour in the direction their 09:00 hour set, and earns more than bills after costs.

## The mechanism

Shen, Urquhart and Wang (2022), on the New York session, where crypto volume peaks, as in `crypto-intraday-momentum-ny`.

## The exact rule

`crypto-intraday-momentum-ny`'s rule with one value changed: `first: 4` in place of 5. `family: crypto-intraday-momentum`.

## The result expected, and what refutes it

Expected: a positive mean return before costs on the held hours, and a mean excess over the benchmark after costs.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio over the family's trials is below the harness's level. Yahoo keeps about two years of hourly bars, so the test has little power.

## The result

The test: `scripts/backtest.py crypto-intraday-momentum-ny-timed`, on Yahoo's hourly bars from 2024-12-03 to 2026-12-02 (17,470 periods), on the fixed feed and clock (#1229, #1235), with idle cash at the three-month bill rate. Tax isn't applied, because the tax rules here don't cover shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over its family's 4 trials (#1217). StepM doesn't reject a zero alpha, and the mean excess over the benchmark is −0.000082 a period.

| Metric | Strategy, net | Cash |
| --- | --- | --- |
| Total | −74.5% | +8.3% |
| A year | −49.6% | +4.1% |
| Volatility | 10.1% | 0.0% |
| Sharpe ratio | −6.72 | +526.20 |
| Max drawdown | −75.5% | 0.0% |

The book was in the market 4.2% of the hours. Costs came to 72.4% of capital. The harness reports that the return before costs isn't positive, so the costs take all of the Sharpe ratio.

**The thesis did not hold.** Both refutations apply: the mean excess after costs is below zero, and the DSR is under the level. `crypto-intraday-momentum-ny`, on the same feed, made −77.9% net. The signal has no edge before costs, read from either hour. As in `crypto-intraday-momentum-timed`, the coins' spreads are range-estimated (#1175). The cash benchmark's Sharpe ratio is large only because bills barely move. Two years or so of hourly bars give the test little power either way.
