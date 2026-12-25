# A high-yield mutual fund above its 200-day average, out for at least 30 days

Draw `draw-1211042004`: a revise draw of `vwehx-200-day-trend`, for a weekly strategy in the bond market. This thesis was written before any test.

## In brief

- **Claim:** A wait of 22 weekdays before each return to a high-yield fund obeys Vanguard's 30-day rule and keeps the trend rule's edge.
- **Rule:** Each week, hold VWEHX after 22 straight days of its total return above its 200-day average, else bills.
- **Result:** Sharpe +0.34 against VWEHX's +0.36 from 1980 to 2026, with a drawdown of 14% against 31%; rejected.

## The claim

The rule of `vwehx-200-day-trend` can be made tradable in the fund that it holds, and keep its edge. VWEHX, the Vanguard High-Yield Corporate Fund, held only while its total-return level has been above its 200-day average on each of its last 22 daily bars, and three-month bills otherwise, earns a higher Sharpe ratio than VWEHX bought and held, with a smaller drawdown.

## What failed before, and what this changes

`vwehx-200-day-trend` was a candidate: Sharpe +0.47 against VWEHX's +0.43 from 1980 to 2026. Its write-up found three faults:

- **It can't be traded as tested.** Vanguard's frequent-trading policy bars a purchase into a fund within 30 days of a redemption from it (as `vwehx-stale-nav-equity-lead` describes it). Of its 53 spells out of the fund, 29 lasted 30 calendar days or less.
- **It lost in fast falls.** Most exits lost: it did better than the fund in only 15 of 53. In 2020 it left after most of the fall and missed the rise.
- **One spell carries the edge,** 2008-06-24 to 2009-04-21, and the edge did not hold after the source's date.

This unit changes only the way back in. It leaves the fund at the first weekly tick where the level is at or below its 200-day average, as before. It comes back only when the level has been above the average on each of the last 22 daily bars. 22 weekdays span at least 30 calendar days, so every spell out of the fund is at least 30 days long, and each purchase obeys Vanguard's policy. The value 22 comes from the policy, not from a search, and no other value is tried.

## The mechanism

The mechanism of `vwehx-200-day-trend` stays: high-yield bonds trade seldom, so a fund's NAV follows news slowly, and credit losses come in cycles that last months. A short dip below the average that recovers at once is mostly noise. The 22-day wait skips the re-entries after such dips, which the old rule paid for with a switch and then, often, a second exit. Who loses: the fund's holders who redeem late in a credit crisis.

The cost of the wait is the first month of each recovery. In 2009 the fund rose fast from its low, and the wait gives up part of that rise.

## The sources

- Counterpoint Mutual Funds (2017), "Trend Following in High Yield: Appearances Can Be Deceiving", published 2017-08-23 (<https://counterpointfunds.com/trend-following-in-high-yield-appearances-can-be-deceiving/>), as `vwehx-200-day-trend` cites it, for the 200-day average of total return. It gives no exact sample end, so the backtest is split at its publication.
- Vanguard's frequent-trading policy, as `vwehx-stale-nav-equity-lead` and `vwehx-200-day-trend` describe it: no purchase into a fund within 30 days of a redemption from it. It sets the wait, not the edge. Its page at the address I tried gave HTTP 404 on 2026-12-10, so I cite the policy only as those write-ups give it.

## What the dependency graph says

The rule reads only VWEHX's own total-return level. It rests on no edge of the dependency graph.

## The exact rule

- Ticker: VWEHX. Horizon: weekly. Benchmark: VWEHX bought and held.
- Signal: at the start of each week, hold VWEHX when the least of the last 22 daily values of (the total-return level, with dividends reinvested, less the mean of its last 200 daily levels) is above 0.
- Parameters: `window: 200`, from the source; `wait: 22`, from the policy; `zero: 0`.
- Sizing: the whole book long VWEHX while the signal holds, else three-month bills.
- Family: `hyg-total-return-trend`. It is the third trial of the family.

## The result expected, and what refutes it

Expected: fewer exits than the 53 of `vwehx-200-day-trend`, no spell out shorter than 30 days, a Sharpe ratio above VWEHX's, and a drawdown well below VWEHX's 31%.

Refuted if the net Sharpe ratio is at or below VWEHX's, or if the harness's checks reject it. An edge that only the years before 2017-08-23 give would also count against it. I already know the old rule's result, so I know the 2008 spell is in the sample. The wait doesn't change the exit, so that spell stays.

## The result

**Rejected.** `scripts/backtest.py vwehx-200-day-trend-30-day-out` ran the spec on 1980-11-18 to 2026-12-09, 11,608 daily periods, net of costs and before UK tax. It is the third trial of the family `hyg-total-return-trend`.

| Metric | Strategy, net | VWEHX bought and held |
| --- | --- | --- |
| A year | +5.4% | +6.3% |
| Volatility | 3.7% | 5.3% |
| Sharpe ratio | +0.38 | +0.43 |
| Max drawdown | -13.9% | -31.4% |

- The deflated Sharpe ratio is 0.925 over 3 trials, below the level of 0.95.
- StepM doesn't reject zero alpha, and the mean excess over VWEHX is -0.000018 a period.
- It holds VWEHX 73% of the time, against 81% for `vwehx-200-day-trend`. Costs take 2% of its Sharpe ratio before costs.

**After the source.** The edge did not hold after 2017-08-23. In the 2,336 periods after it, the record gives a Sharpe ratio of +0.44 against VWEHX's +0.65, with a mean excess of -0.008% a period. Before it, the record gives +1.70 against +1.32. These split figures don't subtract the bill rate. Over bills, the Sharpe ratio after the source is -0.35 against +0.15.

## What the wait did

I computed these figures from the recorded returns after the test. They chose nothing in the rule. A day is out of the fund when its return is nearer the bill rate than the fund's return. By that count, `vwehx-200-day-trend` has 52 spells out of the fund, and its write-up counts 53.

- **It made the rule tradable.** It left the fund 38 times, and each spell out lasted 33 calendar days or more. None breaks Vanguard's rule of 30 days. Of the old rule's 52 spells, 27 lasted 30 days or less.
- **It made most exits worse.** It did better than the fund in 10 of its 38 spells out. A spell out now ends a month after the fund recovers, so each one gives up the start of the recovery.
- **It gave up part of 2008.** The old rule was out until 2009-04-20, and this one until 2009-05-19. In its spell out, the fund lost 9.9%, against 13.4% in the old rule's.
- **It lost more in 2020.** It left on 2020-03-17, as the old rule did, and was out until 2020-08-03, eight weeks longer. The fund rose 12.8% in that spell.
- **Without the 2008 spell**, 2008-06-24 to 2009-05-19, its Sharpe ratio over bills is +0.38 against the fund's +0.50.

| Span | Strategy | VWEHX |
| --- | --- | --- |
| 1980 to 1986 | +0.53 | +0.39 |
| 1987 to 1992 | +0.23 | +0.05 |
| 1993 to 1999 | +0.91 | +0.82 |
| 2000 to 2006 | -0.34 | +0.28 |
| 2007 to 2009 | +1.28 | +0.11 |
| 2010 to 2019 | +1.23 | +1.42 |
| 2020 | -1.21 | +0.43 |
| 2021 and 2022 | -0.32 | -0.81 |
| 2023 to 2026 | -0.52 | +0.29 |

Each Sharpe ratio in the table is over bills.

## Did the thesis hold?

No. The wait made the rule obey the fund's 30-day rule, as planned, but the edge did not survive it. The Sharpe ratio fell from +0.47 to +0.38, below VWEHX's +0.43. The drawdown stays less than half of the fund's. So the old candidate's edge came in part from fast returns to the fund, which a holder of VWEHX at Vanguard can't make. The family's one candidate, `vwehx-200-day-trend`, is not tradable in the fund that it tests, and its tradable form is rejected.

The rule could be traded without a wait in a high-yield ETF, such as HYG, but `hyg-total-return-trend` already tests HYG from 2007, with a 20-day average. A test of the 200-day rule in HYG is a separate trial of this family.

## What it had to do without

- **Daily prices before 1985,** as `vwehx-200-day-trend` says: the fund's close changes about once a month from 1980 to 1984, so a wait of 22 bars then is a wait of one or two real prices.
- **A fund's cost model.** The harness charges VWEHX as a US stock, with a fee a share and an estimated spread. A no-load fund has no spread, so the costs are overstated, but they take only 2% of the Sharpe ratio.
- **The policy's own text.** I cite Vanguard's 30-day rule as the write-ups before this one give it.

I know of no dataset that would change this result, so the spec has no `wanted` entry.

## Literature issues opened

None. Issue #2286 covers Counterpoint Mutual Funds (2017). Vanguard's frequent-trading policy is a fund's rule, not a source of an edge.
