# Long the euro against the dollar in US trading hours, its gate re-timed

A revision of `eurusd-us-hours` for #1260. `eurusd-us-hours` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** With the window read from the right bar, the dollar falls against the euro in US hours.
- **Rule:** Hold EURUSD long from 12:00 to 20:00 London time, else bills.
- **Result:** Sharpe -0.96 against EURUSD's -0.11 from 2003 to 2026, with a drawdown of 79% against 43%; rejected.

## What failed in `eurusd-us-hours`

#1235 made `clock` read the start of the bar that a rule acts on, and the order fills at that bar's close. A rule acts on a bar and fills at that bar's close (#1235). With `us_start: 12` and `us_end: 20`, the rule acts on the bars from 12:00 to 19:00 London time, so it holds EURUSD from 13:00 to 21:00. With `us_start: 11` and `us_end: 19`, it acts on the bars from 11:00 to 18:00, and holds from 12:00 to 20:00, the hours the write-up names.

## The claim

Held from 12:00 to 20:00 London time, EURUSD rises on average, and the rule earns more than EURUSD bought and held after costs.

## The mechanism

Breedon and Ranaldo (2013) find that a currency tends to weaken in its own country's trading hours, so the dollar falls against the euro in US hours.

## The exact rule

`eurusd-us-hours`'s rule with two values changed: `us_start: 11` and `us_end: 19`. `family: eurusd-us-hours`.

## The result expected, and what refutes it

Expected: a positive mean return before costs on the held hours, and a mean excess over the benchmark after costs.

Refuted if the mean excess over EURUSD bought and held after costs is at or below zero, or the deflated Sharpe ratio over the family's trials is below the harness's level. Yahoo keeps about two years of hourly bars, so the test has little power.

## The result

The test: `scripts/backtest.py eurusd-us-hours-timed`, on Yahoo's hourly bars from 2024-02-15 to 2026-12-02 (17,247 periods), on the fixed feed and clock (#1229, #1235), with idle cash at the three-month bill rate.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over its family's 2 trials (#1217). StepM doesn't reject a zero alpha, and the mean excess over the benchmark is −0.000386 a period.

| Metric | Strategy, net | EURUSD |
| --- | --- | --- |
| Total | −99.9% | +8.5% |
| A year | −90.5% | +3.0% |
| Volatility | 11.2% | 6.6% |
| Sharpe ratio | −20.88 | +0.48 |
| Max drawdown | −99.9% | −8.0% |

The book was in the market 33.6% of the hours. Costs came to 102.2% of capital. The harness reports that the return before costs isn't positive, so the costs take all of the Sharpe ratio. It passes the tax check, after UK tax.

**The thesis did not hold.** Both refutations apply: the mean excess after costs is below zero, and the DSR is under the level. `eurusd-us-hours`, on the same feed, made −99.8% net. Held in the hours the write-up names, the euro still did not rise before costs, so the thesis fails whatever the costs. The costs are far too high to read: the harness charges an FX pair the stock fee a share (#1189), so the size of the loss says nothing about the rule. Two years or so of hourly bars give the test little power either way.

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

The pairs now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-05-04 to 2026-12-18, 147,540 hourly periods. Yahoo's history started on 2024-02-15.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -4.9% | -100.0% |
| Sharpe ratio, net | -1.93 | -0.82 |
| Maximum drawdown | -15.6% | -100.0% |
| Costs, of capital | 20.3% | 132.4% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule loses all its capital. The bars at its worst hours are normal. The equity falls year by year, as it also fell in the 3-year Yahoo test. Over 23 years, those losses compound to zero.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-05-04 to 2026-12-18, 147,540 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -100.0% |
| Sharpe ratio, net | -0.82 | -1.11 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 132.4% | 142.6% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule still loses all its capital at the quoted spread. So the high estimate was not the cause of the loss.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rule.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -100.0% | -4.7% |
| Sharpe ratio, net | -1.11 | -0.96 |
| Maximum drawdown | -100.0% | -78.6% |
| Costs, of capital | 142.6% | 170.1% |
| Mean gross exposure | 18.5% | 33.3% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The rule no longer loses all its capital. The verdict does not change.
