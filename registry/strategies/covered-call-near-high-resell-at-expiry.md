# Buy the call back after a fall, and sell the next one only at an expiry

Draw `draw-1228081236`: a revise draw for a daily strategy in the options market. It revises `covered-call-near-high-level-beta`. I commit this thesis before any test.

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
