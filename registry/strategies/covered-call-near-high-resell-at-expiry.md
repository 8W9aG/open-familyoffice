# Buy the call back after a fall, and sell the next one only at an expiry

Draw `draw-1228081236`: a revise draw for a daily strategy in the options market. It revises `covered-call-near-high-level-beta`. I commit this thesis before any test.

## In brief

- **Claim:** Selling the next call only at an expiry, after a fall, beats the covered call held all the time, also after tax.
- **Rule:** Hold `CBOE-BXM` until `SPY` is 10% below its one-year high, then 62% in `SPY` until an expiry near the high.
- **Result:** Sharpe +0.46 against CBOE-BXM's +0.42 from 2002 to 2026, with a drawdown of 36% against 40%; candidate.

## The claim

Hold the covered call while the S&P 500 is within 10% of its one-year high. After a deeper fall, buy the call back at once, and hold 62% in the index and 38% in Treasury bills. Sell a call again only on a monthly expiry on which the index is back within 10% of its high. This earns a higher net Sharpe ratio than the covered call held all the time, and than the parent rule, which goes back to the call on any day.

## What failed, and what this changes

`covered-call-near-high-level-beta` had a Sharpe ratio of 0.45 against 0.42 for `CBOE-BXM`. Before tax it was ahead. After costs and tax its monthly Sharpe ratio was 0.024 below the benchmark's. It switched 99 times in 25 years, because the index often crosses the line of 10% several times in one fall. Its write-up names a second fault: the gate can turn on any day, so the rule often entered a call sold up to a month before, at another strike.

This revision changes only the way back. The way out, the gate, its window, its floor and the 62% don't change.

## The mechanism

- **An old call is a poor thing to buy into.** The index comes back within 10% of its high after a rise. The call that `CBOE-BXM` then holds was sold lower, so it is often in the money. Its delta is near one, it cancels most of the stocks, and it has little time value left to earn. The rule pays a spread for a position that is close to bills. On an expiry, the index sells a new call at the money, with all its time value ahead.
- **Fewer switches cost less.** The rule can go back at most once a month. So a market that crosses the line many times in one month causes one switch out, not several. Each switch that is saved keeps a spread, and puts off the tax on a gain.
- **Who is on the other side.** It is the investor who sells calls by a signal that ignores the option's own calendar, and pays the spread for a call that has already paid most of its premium.

Against it:

- **The wait can miss premium.** The rule holds no call for up to a month after the recovery. When the market then goes sideways, the old call would still have earned something.
- **The wait moves the stock exposure.** 62% in stocks is more than the net exposure of a covered call deep in the money. A second fall after a false recovery then costs the rule more than the parent.
- **The number of events is small.** The two rules differ only on the days between a recovery and the next expiry. The gain can't be large, and it will be hard to tell from chance.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). It shows that a covered call's stock exposure drifts with the delta of the call after the sale, and that this drift adds risk with no significant return. The beta of 0.62 is theirs. They test neither a gate on the drawdown nor a wait for the expiry.

**Hindsight.** This is the third rule of its family on one sample. The idea comes from the parent's write-up, which I read before this thesis: its number of switches, its loss after tax, and its returns by span. That write-up also shows that `CBOE-BXM` beat the 62% in the slow rebounds of 2009 and 2022, which counts against a longer wait. I have computed no return or risk of this rule.

## What the dependency graph says

`CBOE-BXM` and `SPY` have no report in `docs/tickers/`. The thesis uses no edge.

## The exact rule

- **Tickers:** `CBOE-BXM` and `SPY`. **Benchmark:** `CBOE-BXM` bought and held, as for the parent.
- **Rebalance:** daily, on daily bars.
- **Signal:** `SPY`'s last close over its highest close of the last 252 trading days, with dividends excluded.
- **Out of the call:** when the signal falls to 0.90 or below, hold 62% in `SPY` and the rest in bills.
- **Back to the call:** on the day of a monthly expiry, when the signal is 0.90 or more, hold 100% in `CBOE-BXM`. The index sells its new call on that day. The rule fills at that day's close.
- **Otherwise:** keep the side of the day before.
- **The expiry** comes from `market.ahead` in `macro-calendar`, which is known a year ahead.
- **Parameters:** `year: 252`, `floor: 0.9` and `beta: 0.62`, as in the parent. None is tuned, and this draw will try no other value. The rest are facts of the calendar or tell the two tickers apart.
- **Timing:** the rule acts on day d, reads the closes up to d − 1, and fills at the close of d.
- **Costs:** the registry's spread of each ticker and the roll cost of `CBOE-BXM`.
- **Sample:** from 2002, when `CBOE-BXM` starts.

## The result expected, and what refutes it

Expected: about half of the parent's 99 switches, the call held on 70% to 78% of days against the parent's 80%, and a Sharpe ratio within 0.03 of the parent's 0.45. The label may be `candidate` even if the thesis fails, because the rule holds stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-BXM`.
- The net Sharpe ratio is at or below that of the parent, `covered-call-near-high-level-beta`, on the same days.
- The monthly Sharpe ratio after costs and tax is still at or below that of `CBOE-BXM`.
- On the days when this rule holds the 62% and the parent holds the call, 62% in `SPY` returned no more on average than `CBOE-BXM`, each over bills.

## The test

`uv run python scripts/backtest.py covered-call-near-high-resell-at-expiry`, on 2026-12-28. It ran once, on daily bars from 2002-03-26 to 2026-12-24 (6,229 periods), with each ticker's spread and the roll cost of `CBOE-BXM`. The deflated Sharpe ratio counts three trials: this rule and the two earlier members of its family. I reran both at the time of their own records. Their returns and their verdicts didn't change, and their deflated Sharpe ratios fell from 0.967 to 0.963 and from 0.984 to 0.981.

**I corrected the spec before the run, not after it.** I first compared the rule's daily positions, with no returns, against a rebuild from `SPY`'s closes and the third Fridays. The first spec bought on the eve of some expiries, because a rule reads today's countdown at the newest bar and each older bar's own countdown before it. It differed on 45 days. The corrected spec matches the rebuild on all 6,229 days. The rule in the thesis didn't change.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The rule still trails `CBOE-BXM` after tax, which is one of the four refutations. The label rests on the deflated Sharpe ratio, 0.984 against the level of 0.95. That check asks only whether the rule beats bills. The checks on what the rule adds fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.023 below the benchmark's (one-sided p = 0.78). The parent's was 0.024 below.
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Shared pool:** it does not qualify. The null test gives p = 0.068 against the level of 0.05.

These returns are net of costs and before UK tax:

| 2002 to 2026 | The rule | The parent | `CBOE-BXM` |
| --- | --- | --- | --- |
| Total | +359% | +344% | +314% |
| Return a year | +6.4% | +6.2% | +5.9% |
| Volatility | 12.3% | 12.2% | 13.7% |
| Sharpe ratio | +0.46 | +0.45 | +0.42 |
| Max drawdown | −35.7% | −35.3% | −40.3% |
| Switches | 43 | 99 | 0 |

The rule's alpha after the Fama–French five factors and momentum is −1.0% a year (standard error 0.7%).

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of `CBOE-BXM` | Yes, +0.46 against +0.42 |
| Sharpe ratio above that of the parent | Yes, by 0.01 |
| Monthly Sharpe ratio after costs and tax above that of `CBOE-BXM` | **No**, 0.023 below |
| 62% in `SPY` returned more than `CBOE-BXM` while the rule waited | Yes, by 1.6 points a year, with a 95% interval from −10.2 to +13.9 |

The figures from here on are my own computations from the records' daily returns, net of costs and before UK tax. The intervals come from a circular block bootstrap in blocks of 63 days, with 4,000 draws. For the Sharpe ratios over bills, with no adjustment for autocorrelation, the gap over `CBOE-BXM` has a 95% interval from −0.07 to +0.16. The gap over the parent has one from −0.03 to +0.05.

**The wait more than halved the switches, and that was worth little.** The two rules differ on 292 days, in 48 waits with a median length of 4 days. The sum of this rule's daily gaps over the parent is +3.4 points in 25 years. About 1.4 points of it are the costs of the parent's switches on those days. About 1.8 points are the return of 62% in `SPY` over `CBOE-BXM`, which its interval can't tell from zero. The rule was ahead of the parent in only 22 of the 48 waits.

**Fewer switches didn't mend the loss after tax.** They moved the gap from −0.024 to −0.023. So the parent's many switches were not the main cause of it. This test doesn't show what the main cause is.

**The old call was not deep in the money.** The mechanism says that the parent bought a position close to bills. On the 292 waiting days, `CBOE-BXM` had a beta to `SPY` of 0.49 (95% interval from 0.38 to 0.61, from draws of whole waits). That is close to the beta of a new call at the money. So the old call was, on average, an ordinary one, and there was little to avoid.

**By span,** as Sharpe ratios over bills with no adjustment for autocorrelation:

| Span | Days with the call sold | The rule | The parent | `CBOE-BXM` |
| --- | --- | --- | --- | --- |
| March 2002 to 2009 | 61% | +0.15 | +0.15 | +0.15 |
| 2010 to 2019 | 86% | +0.57 | +0.57 | +0.62 |
| From 2020 | 76% | +0.60 | +0.56 | +0.36 |

- **After the source.** The rule trailed `CBOE-BXM` before Israelov and Nielsen's sample ends in 2014, at +0.42 against +0.44. It led after it, at +0.88 against +0.75, on a basis that doesn't subtract bills. The mean excess after the date is above zero, so the `after the source` check passes. The paper doesn't test this rule, and the year 2020 is in that span.
- **What I expected and what came.** I expected about half of the 99 switches, and there were 43. I expected the call on 70% to 78% of days, and it was 75%. I expected a Sharpe ratio within 0.03 of the parent's, and it was 0.01 above.
- **What this says about the family.** Three rules on one sample have now moved the Sharpe ratio from 0.39 to 0.46. Nearly all of that came from the level stock exposure. The timing of the way back adds almost nothing, so I see no reason to tune it.

## What it did without

- **The delta and the strike of each day.** The rule waits for the expiry whatever the old call is worth. With the call's own delta, a rule could wait only when the call is deep in the money. The beta above says that this is seldom the case.
- **Many large falls.** Only 25% of the days have no call sold, in a few long blocks.
- **Costs before 2008.** The roll cost comes from quotes of 2008 to 2026. Spreads were probably wider before.

I list no dataset under `wanted`. Better deltas would not add more large falls, and those limit this test.

## Literature issues opened

None. The one source has its review in `docs/literature/covered-calls-uncovered.md`. One web search for work on when to sell the next call found nothing that the thesis rests on.
