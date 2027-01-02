# Two central banks and a month-end fix, in one shared currency pool

Draw `draw-1230085519`: an explore draw for an hourly portfolio in the fx market. This thesis was written before any test of the portfolio.

The draw suggested `eurusd-real-value-band`, `hyg-financial-conditions-easing` and `sphd-schd-yield-quality-duel`, with `shrunk_min_variance` weighting. The portfolio holds none of them. They decide each quarter, week and month, so an hourly book of them would be a slow book on an hourly clock. Two of them are not in fx. The section on the exact rule says why the weighting differs too.

## In brief

- **Claim:** Three event-timed currency rules sharing one pool earn more over bills than any one of them, because their events rarely coincide.
- **Rule:** Give the whole book to `eurusd-post-ecb-drift-buffered`, `fomc-eurusd-dollar-short` or `month-end-fix-gbp-spy-hour` when it asks, split pro rata when two ask, else hold bills.
- **Result:** Sharpe +0.64 against buy and hold's -0.18 from 2003 to 2026, with a drawdown of 9% against 50%; candidate.

## The claim

Three hourly currency rules hold a pair only around scheduled events: the days after an ECB decision, the day around an FOMC statement, and the hour before the month-end London fix. Each leaves the book in bills for at least 80% of the hours. One shared pool gives each rule the whole book when it asks for it. The claim is that the pool's excess return over bills is above that of each member alone, and that its Sharpe ratio over bills is above that of both of the two larger members.

## The members

| Member | Event | Holds | Sharpe over bills, own record | Time in market |
| --- | --- | --- | --- | --- |
| `eurusd-post-ecb-drift-buffered` | each scheduled ECB decision | EURUSD for 120 hourly bars, on the sign of its three-hour reaction | +0.34 | 19.2% |
| `fomc-eurusd-dollar-short` | each scheduled FOMC statement | EURUSD long from 24 hours before to 3 hours after | +0.24 | 3.5% |
| `month-end-fix-gbp-spy-hour` | the last weekday of each month | GBPUSD from 15:00 to 16:00 London time, on the sign of SPY's month | +0.84 | 0.2% |

**The members were chosen by their results.** The registry has 26 hourly rules on dollar pairs, all rejected. Only four have a Sharpe ratio above zero from 2003. The fourth, `month-end-fix-move-fade`, is left out because it trades the pound in the same hour as `month-end-fix-gbp-spy-hour`, by another sign. So this selection saw the members' own records over the whole sample. A good result here is weak evidence, and the spec sets `chosen_by_results: 2026-12-30`, so only returns after that date can earn a paper trade.

`month-end-fix-gbp-spy-hour` carries more hindsight: its pair and its signal were picked after a look at the same data (#4768).

## The mechanism

Each member has a different payer:

- **After the ECB:** slow investors change their currency positions over the days after a decision. They pay whoever moved first.
- **Around the FOMC:** dealers with limited capital hold currency risk through the Fed's decision, and are paid for it in a weaker dollar.
- **Before the month-end fix:** funds that hedge US shares must trade at the fix, whatever the price. The month's return on US shares gives the side.

The pool adds nothing to these edges. It only uses idle capital. The events fall mostly at different hours, so the excess returns should add almost in full, while the volatilities add as squares. An FOMC statement often falls within five trading days of an ECB decision. Then the two euro rules share the book, and they cancel when the ECB rule is short.

`fx-hourly-event-clock-invvol` tried the same clock with four other event rules, and lost 3.3% a year. Its members had negative excess returns once their history went back to 2003, and pooling added up the losses. These members differ in one way: each has a positive excess return after costs over that history.

## The sources

- Brooks, Katz and Lustig (2018), for the drift after a decision (#1139). It covers US Treasuries after FOMC decisions, not the euro.
- Mueller, Tahbaz-Salehi and Vedolin (2017), for the dollar around the FOMC (#1234).
- Serfaty (2026), for the pound before the month-end fix ([review](../../docs/literature/costs-first-locked-rules.md)).
- The pool's own claim has no source, so the portfolio has no split at a source's date.

## What the dependency graph says

The latest build has no usable edge into `EURUSD` (section 4 of its [report](../../docs/tickers/EURUSD.md)). `GBPUSD` has no report. No member rests on an edge, and the portfolio uses none.

## The exact rule

- **Members:** the three above, each as registered.
- **Weighting:** `shared_pool`, with no `cap`. Each member asks for its gross exposure now, which is the whole book or nothing. When two ask at once, each gets half.
- **Why not `shrunk_min_variance`:** a member in bills has no variance, so that weighting would also pass the book from event to event. It would differ only when two members hold at once. There it would reset the split each hour from 120 or more noisy returns, and each reset pays a minimum commission.
- **Buffer:** `buffer: 0.10` on the net weights, the value that `eurusd-post-ecb-drift-buffered` uses, so that hourly drift does not trade.
- **Benchmark:** the harness's own for these members, which is bills.

One set of values is tried.

## The result expected, and what refutes it

The members' own excess returns are about +1.3%, +0.5% and +0.9% a year, at volatilities of 4.1%, 2.0% and 1.0%. If they were independent and never overlapped, the pool would earn about +2.7% a year over bills at 4.7% volatility, a Sharpe ratio near +0.57. Overlap should take a little off, so the expectation is +0.45 to +0.57.

That is below the pound rule's own +0.84. The pool sizes by request and not by risk, so the noisy ECB rule dominates it. The claim does not say that the pool has the best ratio.

**Refuted if** the pool's excess return over bills is at or below +1.3% a year, the best member's, or if its Sharpe ratio over bills is at or below +0.34.

## The test

The harness ran the portfolio on Dukascopy's hourly bars from 2003-05-04 to 2026-12-30, 147,710 hourly periods, as of 2026-12-30 09:00 UTC. The record is `backtests/portfolios/fx-hourly-central-banks-month-end-pool.json`. One set of values was tried.

A first run was stopped by a two-hour limit before it wrote a record, and showed no result. The second run used the same harness code, but each slow simulation ran once in a process of its own and was kept on disk. The ECB rule's targets depend only on the visible data and the time, so they were computed once for all the runs. A random 1,500 of the 147,711 times were computed again directly, and none differed. The fragility report, which changes the prices, computed its targets directly.

## The result

**Verdict: `candidate`.** The figures are net of costs and carry, and before UK tax. The excess and Sharpe ratio of each row are over bills.

| | Excess a year | Volatility | Sharpe ratio |
| --- | --- | --- | --- |
| The pool | +2.9% | 4.5% | +0.65 |
| `eurusd-post-ecb-drift-buffered` alone | +1.4% | 4.1% | +0.34 |
| `fomc-eurusd-dollar-short` alone | +0.5% | 2.0% | +0.24 |
| `month-end-fix-gbp-spy-hour` alone | +0.8% | 1.0% | +0.84 |

- **Return and drawdown:** the pool returned 4.7% a year, with a largest drawdown of 8.8%.
- **Checks passed:** the deflated Sharpe ratio is 0.999 over 1 trial, StepM rejects a zero alpha, and the monthly Sharpe gap over the benchmark has a one-sided p of 0.002.
- **Check failed:** member selection. No period ends after the members were chosen on 2026-12-30, so the portfolio can't earn a paper trade yet.
- **Exposure:** it held a pair for 21.6% of the hours, and did better than 99.7% of random entries with the same exposure (p = 0.004).
- **Costs:** 26.0% of the starting capital over the whole run, or 11% of the Sharpe ratio before costs.
- **Halves:** the Sharpe ratio was +0.64 to February 2015 and +0.71 after it. The pool lost to bills in 9 of the 24 calendar years, 2025 and 2026 among them.

**The benchmark is weak.** The thesis said that the harness would compare with bills. It compared with the two pairs bought and held, which lost 0.1% a year with a drawdown of 49.6%. The comparison with bills is the stricter one here: the mean excess has a t-statistic of 3.2 over all hours.

## Did the thesis hold?

**Yes, by both of its own tests.** The excess of 2.9% a year is above the refuting level of 1.3%, and the Sharpe ratio of +0.65 is above +0.34. It is also a little above the expected range of +0.45 to +0.57. As the thesis said, the pound rule alone has a better ratio, at +0.84, but a much smaller return.

**Where the excess came from.** Computed after the test, by which members alone held a pair in each hour:

| Hours in which | Hours | Pool's excess a year |
| --- | --- | --- |
| only the ECB rule held | 26,584 | +1.35% |
| only the FOMC rule held | 3,429 | +0.89% |
| only the pound rule held | 256 | +0.80% |
| both euro rules held, with or without the pound rule | 1,687 | 0.00% |
| any other hour, mostly the cost of closing | 115,754 | −0.11% |

So the events did pay at different times, and the hours in which the euro rules overlap added nothing.

**The pool earned about 0.2% a year more than its members' sum.** In the hours when only the FOMC rule held, that rule alone earned 0.69% a year and the pool 0.89%. The pool has a trading buffer and that rule has none, so fewer hourly resets are the likely cause. I did not test this separately. That part is a gain from the buffer and not from pooling.

**How far to trust it.** The result is mostly arithmetic on three records that were already known to be positive:

- The three were picked from 26 hourly rules on dollar pairs by their results. The deflated Sharpe ratio counts one trial, so it doesn't correct for that choice, and 0.999 overstates the evidence.
- The pound rule's pair and signal were also picked on this sample (#4768), and it gives over a quarter of the excess in 0.2% of the hours.
- Only returns after 2026-12-30 can test the pool. Eight FOMC statements, eight ECB decisions and twelve month ends a year give that evidence slowly.

## What it had to do without

- **Returns after the choice of members.** There are none yet.
- **A tax figure for the short positions.** The harness has no tax rules for them, so the excess in the verdict is before tax.
- **A cleaner sign for the ECB rule.** `eurusd-post-ecb-drift-buffered` already asks under `wanted` for a dataset of policy surprises, so this spec adds none.

## Literature

Each source already has a review or an open issue: #1139 for Brooks, Katz and Lustig, #1234 for Mueller, Tahbaz-Salehi and Vedolin, and the review of Serfaty. No new issue was opened.
