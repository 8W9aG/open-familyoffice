# The euro against the dollar on its five-year real change

Draw `draw-1202044253`: a revise draw for `fx-five-year-value` (quarterly, fx). `fx-five-year-value` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** The euro reverts to its real value over five years, so a long or short bet on that gap beats holding EURUSD.
- **Rule:** At the start of each quarter, hold EURUSD long if the euro's five-year real change is negative, short if it is positive.
- **Result:** Sharpe +0.07 against EURUSD's -0.23 from 2009 to 2026, with a drawdown of 28% against 37%; rejected.

## What failed in `fx-five-year-value`

It held EURUSD and USDJPY each long if its base currency fell over five years, short if it rose, on the *nominal* change. It was rejected: a DSR of 0.744, and +0.7% a year, below bills. Its write-up names the main gap: Asness, Moskowitz and Pedersen's currency value is the five-year change *less the change in relative CPI*, and a rule over two pairs couldn't read each pair's own two CPIs (#1188).

## The claim

On the real change, the value signal works where the nominal one didn't. A unit with one pair can read that pair's own CPIs as shared series, so this one holds EURUSD only: long when the euro's five-year real change against the dollar is negative (the euro is cheap in real terms), short when positive. The book earns more than bills after costs and carry.

## The mechanism

As in `fx-five-year-value`: over years, real exchange rates revert toward purchasing power parity. A nominal fall that only matches higher inflation doesn't make a currency cheap, so the real change is the signal the theory names, and the nominal one mixes in inflation.

## The sources

- Asness, Moskowitz and Pedersen (2013), reviewed in `docs/literature/value-momentum-everywhere.md`: currency value is "the 5-year change in purchasing power parity", the five-year spot change less the change in relative CPI.
- FRED's `CP0000EZ19M086NEST`, the euro area's harmonised index of consumer prices (monthly, not seasonally adjusted, from 1996-12), and `CPIAUCSL`, the US CPI, each read as it was known at the time (#1074, #1102, #1133). The HICP is registered as an untradable ticker in this PR.

## The exact rule

- Ticker: EURUSD only. It earns the euro's short rate less the dollar's (#1081).
- Horizon: quarterly.
- Score: minus the euro's five-year real change, `(0 − r_S) − (π_EZ − π_US)`, where `r_S` is EURUSD's return over `window: 1260` daily bars, and `π_EZ` and `π_US` are each CPI's change over its last `months: 60` values. Long when the score is above zero, short when below (`side: sign`).
- Benchmark: the default, EURUSD bought and held.

**A new family.** The rule's shape changes, because it adds two CPI series. So it hashes to a new family, not `fx-five-year-value`'s. Keeping the old shape would have meant changing only a window, which the failure gives no reason for.

## The result expected, and what refutes it

Expected: a positive mean excess over bills after costs and carry, and a better Sharpe ratio than `fx-five-year-value`'s 0.12.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. One pair is a very small test.

## The result

The test: `scripts/backtest.py eurusd-real-value`, on Yahoo's daily EURUSD from 2003-12-02 to 2026-12-02 (5,968 periods), with both CPIs from FRED's vintages, the pair's carry, idle cash at the three-month bill rate, and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.750 against the level 0.95. The mean excess over cash is −0.000028 a period.

| Metric | Strategy, net | EURUSD bought and held | `fx-five-year-value`, net |
| --- | --- | --- | --- |
| Total | +19.8% | +24.1% | +22.4% |
| A year | +0.8% | +0.9% | +0.7% |
| Volatility | 7.7% | 9.7% | 9.1% |
| Sharpe ratio | +0.14 | +0.15 | +0.12 |
| Max drawdown | −32.8% | −32.9% | −39.6% |

Mean gross exposure was 78.0%. Costs came to 9.5% of capital, 27% of the Sharpe ratio before costs, within the limit of a third.

**The thesis did not hold.** It named a mean excess over bills at or below zero, or a DSR under the level, as refutations, and both apply. The real change did a little better than the nominal one, a Sharpe ratio of 0.14 against 0.12, on a different universe and span, and about matched holding EURUSD. So the inflation adjustment wasn't what held the value signal back. On one pair over 23 years, the signal earned no more than bills.

## What it did without

- **A cross-section.** One pair, against the paper's ten currencies. A rule over several pairs needs each pair's own CPIs, which the grammar can't read per ticker (#1188).
- **USDJPY.** Japan's CPI would need its own unit, as EURUSD's does here.

## Literature issues opened

None. Its source is reviewed already (`docs/literature/value-momentum-everywhere.md`).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.82% | +1.82% |
| Sharpe ratio, net | +0.084 | +0.084 |
| Maximum drawdown | -27.0% | -27.0% |
| Costs, of capital | 0.6% | 0.7% |
| Deflated Sharpe ratio | 0.222 | 0.222 |

The verdict does not change.
