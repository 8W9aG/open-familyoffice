# SPY intraday momentum with confirmation, its signals re-timed to the acting bar

Draw `draw-1202055002`: a revise draw for `spy-intraday-momentum-confirm` (hourly, equities), in the `spy-intraday-momentum` family. It is one of the units #1260 lists. `spy-intraday-momentum-confirm` stays published unchanged. This thesis was written before any test. The draw was made before #1229 and #1235 fixed the hourly feed and the clock, and was held until both merged.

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
