# SPY intraday momentum with confirmation, its signals re-timed to the acting bar

Draw `draw-1202055002`: a revise draw for `spy-intraday-momentum-confirm` (hourly, equities), in the `spy-intraday-momentum` family. It is one of the units #1260 lists. `spy-intraday-momentum-confirm` stays published unchanged. This thesis was written before any test. The draw was made before #1229 and #1235 fixed the hourly feed and the clock, and was held until both merged.

## In brief

- **Claim:** The confirmation rule failed because its signals read one bar too early, so re-timing them to the acting bar fixes it.
- **Rule:** Hold SPY from 15:30 to 16:00, long when the 09:30 to 10:30 and 13:30 to 14:30 returns are both positive, short when both are negative, else bills.
- **Result:** Sharpe -0.45 and +0.1% a year, against bills' +2.0% a year, from 2000 to 2026, with a drawdown of 28%; rejected.

## What failed in `spy-intraday-momentum-confirm`

Its write-up found that its candidate verdict rested on hourly bars a day late (#1229). On the fixed feed, with `clock` reading the bar the rule acts on (#1235), it is rejected: a net Sharpe ratio of 0.73 and a DSR of 0.84 over its family's trials. Its gate on 14:30 now holds SPY's last half-hour, from 15:30 to 16:00, as its write-up says. But its signals read one bar earlier than they say (#1260). At the 14:30 decision, the bars closed are 09:30 to 13:30, so `lag(price, 5)` reads the previous day's last bar, not the first bar of the day.

## The claim

With the first-bar signal read from the right bar, the confirmation rule trades the last half-hour in the direction the morning set, and earns more than bills after costs.

## The mechanism

As in `spy-intraday-momentum`: Gao, Han, Li and Zhou find that the return from the previous close to the first half-hour predicts the last half-hour, from hedgers of leveraged ETFs and options and from late informed trading. Requiring a later hour of the same day to agree filters days whose early move reversed.

## The sources

- Gao, Han, Li and Zhou (2018), reviewed in `docs/literature/market-intraday-momentum.md`.
- `spy-intraday-momentum-confirm`'s run and its signal table.

## The exact rule

`spy-intraday-momentum-confirm`'s rule with one value changed: `first_bar: 4` in place of 5. At the 14:30 decision, the newest closed bar is 13:30, so four bars back is the 09:30 bar. `return(lag(price, first_bar), one)` is then the return from the previous day's close to 10:30, the paper's first-bar signal on Yahoo's hourly bars. The second signal, `return(price, one)`, is the hour from 13:30 to 14:30. The paper's twelfth half-hour, 15:00 to 15:30, closes after the decision, so the closest hour the rule can read is used instead. Hold SPY from 15:30 to 16:00, long when both signals are positive and short when both are negative, and bills otherwise. `family: spy-intraday-momentum`.

## The result expected, and what refutes it

Expected: a positive mean return before costs on the held half-hours, and a mean excess over bills after costs.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio, over its family's trials, is below the harness's level. Yahoo keeps about two years of hourly bars, so the test has little power.

## The result

The test: `scripts/backtest.py spy-intraday-momentum-confirm-timed`, on Yahoo's hourly SPY from 2024-01-04 to 2026-12-01 (5,071 periods), on the fixed feed and clock (#1229, #1235), with SPY's quoted spread, idle cash at the three-month bill rate, and the cash benchmark. Tax isn't applied, because the rules here don't cover shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.544 against the level 0.95, over its family's 3 trials (#1217). StepM doesn't reject a zero alpha, and the mean excess over cash is −0.000021 a period.

| Metric | Strategy, net | Cash |
| --- | --- | --- |
| Total | +1.9% | +13.4% |
| A year | +0.7% | +4.4% |
| Volatility | 2.5% | 0.3% |
| Sharpe ratio | +0.27 | |
| Max drawdown | −2.8% | 0.0% |

The book was in SPY 7.4% of the hours. Costs came to 4.6% of capital, 70% of the Sharpe ratio before costs.

**The thesis did not hold.** It named a mean excess over bills after costs at or below zero, or a DSR under the level, as refutations, and both apply. The return before costs was positive, since costs take 70% of a positive Sharpe ratio, so the re-timed signal pointed the right way on average. But over two and a half years it earned 0.7% a year, less than bills. Read from the right bar, the signal did worse than `spy-intraday-momentum-confirm`'s, which read the previous day's last bar on the same fixed feed: a net Sharpe ratio of 0.27 against 0.73. So the earlier figure owed nothing to the paper's first-bar signal. Two and a half years of hourly bars give the test little power either way.

## What it did without

- **The paper's twelfth half-hour.** It closes after the decision, so the confirming hour is 13:30 to 14:30.
- **A long sample.** Yahoo keeps about two years of hourly bars.
- **Tax on shorts.** The tax rules don't cover short positions.

## Literature issues opened

None. Its source is reviewed already. This unit covers `spy-intraday-momentum-confirm`'s part of #1260.
