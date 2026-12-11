# A high-yield mutual fund above its 200-day average, out for at least 30 days

Draw `draw-1211042004`: a revise draw of `vwehx-200-day-trend`, for a weekly strategy in the bond market. This thesis was written before any test.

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
