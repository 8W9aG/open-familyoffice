# Two central banks and a month-end fix, in one shared currency pool

Draw `draw-1230085519`: an explore draw for an hourly portfolio in the fx market. This thesis was written before any test of the portfolio.

The draw suggested `eurusd-real-value-band`, `hyg-financial-conditions-easing` and `sphd-schd-yield-quality-duel`, with `shrunk_min_variance` weighting. The portfolio holds none of them. They decide each quarter, week and month, so an hourly book of them would be a slow book on an hourly clock. Two of them are not in fx. The section on the exact rule says why the weighting differs too.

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
