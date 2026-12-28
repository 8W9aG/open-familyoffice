# Covered calls on the S&P 500, held only in the week of the monthly option expiry

Draw `draw-1228030319`: an explore draw for a daily strategy in the options market. The draw suggested `CBOE-CLL`, `CBOE-BFLY`, `CBOE-CNDR`, `CBOE-VXTH` and `CBOE-BXM`. About 50 units already time Cboe's option indices, by volatility, credit, trend or FOMC dates. None times them by the options' own expiry. This thesis was written before any test.

## In brief

- **Claim:** A covered call on the S&P 500 earns more a unit of risk in the week of the monthly option expiry than when it is held all the time.
- **Rule:** Hold `CBOE-BXMD` from the Friday before each monthly option expiry to the close on the expiry's day, else bills.
- **Result:** Sharpe +0.15 against CBOE-BXMD's +0.56 from 1986 to 2026, with a drawdown of 33% against 47%; rejected.

## The claim

Large US stocks earn more in the week of the month's third Friday, when their monthly options expire, than in other weeks. Implied volatility also falls in that week. A covered call gains from both. So a covered call held only in that week, with bills in the other weeks, earns more a unit of risk than the same covered call held all the time.

## The mechanism

- **Hedges are bought back.** Dealers who hold calls that customers sold are short the stock as a hedge. As those calls near expiry, the dealers close the hedge, and so buy the stock. The trade has a timetable, and so it moves the price. The dealers pay for it.
- **Implied volatility falls.** Stivers and Sun link the high returns partly to a fall in option-implied volatility over the week. A seller of a call gains when implied volatility falls.
- **Time value runs out.** The time value of an option near its strike decays fastest in its last days. The seller keeps it. The buyer of the call loses it.

There are reasons to expect little:

- The dates are public, and the paper has been out since 2010 as a working paper. Others can buy ahead of the week.
- The effect is reported for stocks with much option trading. Nothing that I read gives its size for the S&P 500 index.
- In the last week, a call that was sold with a delta of 0.30 is often far from its strike. Then it has little time value left, and the position is close to stock alone.
- Since 2005, weekly options have spread expiries over the month, so the third Friday matters less.
- The rule makes 12 round trips a year.

## The sources

- Stivers, C. and Sun, L. (2013). Returns and option activity over the option-expiration week for S&P 100 stocks. *Journal of Banking & Finance* 37(11): 4226–4240. <https://doi.org/10.1016/j.jbankfin.2013.07.030>. This is the main source. Only [its abstract](https://ideas.repec.org/a/eee/jbfina/v37y2013i11p4226-4240.html) was read. It says that "the weekly returns over option-expiration (OE) weeks (a month's third-Friday week) tend to be high", and it names the two explanations above, as partial ones. It also reports a modest shortfall in the week after. It gives no sample end, so the spec gives only the year of publication.
- [CXO Advisory's summary](https://cxoadvisory.com/calendar-effects/option-expiration-week-stock-return-drill-down) of the working paper of March 2010. It reports 0.45% a week in expiry weeks against 0.12% in other weeks, for 28 large stocks from 1996 to 2008. This is second-hand, and isn't evidence here.
- [Quantpedia's page](https://quantpedia.com/strategies/option-expiration-week-effect) turns the paper into a rule: long S&P 100 stocks in the expiry week, and cash otherwise.
- Carr and Wu (2009), `docs/literature/variance-risk-premiums.md`: sellers of S&P 500 variance earn a premium on average.

The step from stocks to a covered call on the S&P 500 is this thesis's own. The paper tests no option position.

## What the dependency graph says

Cboe's indices are not in the dependency graph, and `docs/tickers/` has no report on them. `registry/graphs/suggested-edges.json` names no edge for them. This thesis uses no edge.

## The exact rule

- **Ticker:** `CBOE-BXMD`, which holds the S&P 500 and sells a one-month 30-delta call each month. It was chosen over the suggested `CBOE-BXM` before any test, for two reasons. Its history starts in 1986, not 2002, so it has about 490 expiries and not about 300. And its call is sold further from the price, so it keeps more of a rise in the stock, which is the main effect in the source.
- **Signal:** `expiry` in `macro-calendar`'s `market.ahead`, the weekdays to the next monthly expiry. It is 5 on the Friday before, 1 on the eve and 0 on the day. Each bar is at 00:00 in New York. The dates are known at least a year ahead.
- **Condition (`when`):** hold while `expiry` is from 2 to 6.
- **Timing:** a rule that acts on day d, at 00:00 UTC, reads the countdown of the weekday before d, and fills at d's close. On the Friday before the expiry week it reads Thursday's 6, and buys at the close. On the expiry's Friday it reads Thursday's 1, and sells at the close. So it holds the returns of Monday to Friday of the expiry week. When Good Friday moves the expiry to Thursday, the five weekdays move with it.
- **Sizing:** all in `CBOE-BXMD`, or all in three-month bills.
- **Parameters:** `near: 2` and `far: 6`. They are the source's week. None is tuned. One trial.
- **Benchmark:** `CBOE-BXMD` held all the time, which is the default.

The index rolls its call on the morning of the expiry's Friday. So the position holds the new call for one day, and pays the cost of the roll.

## The result expected, and what refutes it

- **Expected:** a mean daily return in expiry weeks above that of other weeks, and a net Sharpe ratio a little above the benchmark's +0.57 or so. The rule holds the covered call for about 23% of days, so its return a year is far below the benchmark's.
- **Refuted if any of these holds:**
  - The net Sharpe ratio is at or below the benchmark's.
  - The mean gross daily return in expiry weeks is at or below that of other weeks.
  - The edge over other weeks is gone after 2013.

## The test

`uv run python scripts/backtest.py covered-call-expiry-week`, on 2026-12-28 UTC. It ran on daily bars from 1986-06-24 to 2026-12-24 (10,200 periods), with costs, the monthly roll cost and UK tax. One trial. I changed nothing in the rule after the thesis.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.828 against the level of 0.95, so the rule does not reliably beat bills. The other checks on what it adds fail too:

- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.149 below that of `CBOE-BXMD` held (one-sided p = 0.9994, 487 months).
- **Random times with the same exposure:** the rule's mean return is at the 21st percentile (p = 0.79). So it does not qualify for the shared pool.

| 1986 to 2026 | This rule, net | CBOE-BXMD held |
| --- | --- | --- |
| Total | +386% | +5,390% |
| Return a year | +4.0% | +10.4% |
| Volatility | 8.1% | 15.9% |
| Sharpe ratio | +0.15 | +0.56 |
| Max drawdown | −33.5% | −47.1% |

The rule was in the market on 23.4% of days, in 486 spells. Its alpha after the Fama–French five factors and momentum is −0.7% a year (standard error 1.1%). Each round trip costs about 4 bp with the roll, or about 0.5% a year.

**By week of the expiry cycle.** These are my own computations from the index's daily closes, before costs. They chose nothing in the rule. Each figure is a mean daily return in basis points, with its simple standard error in brackets.

| Span | Expiry week | Week after | Other weeks | Expiry week less all others |
| --- | --- | --- | --- | --- |
| 1986 to 2013 | +6.9 (2.7) | −0.8 (2.6) | +6.1 (1.6) | +2.8 (3.1) |
| 2014 to 2026 | −1.5 (3.5) | +6.2 (3.1) | +5.5 (2.3) | −7.2 (3.9) |
| All | +4.2 (2.2) | +1.5 (2.0) | +5.9 (1.3) | −0.4 (2.4) |

**Did the thesis hold? No.** All three of its tests refute it:

- **The Sharpe ratio:** +0.15 is far below the benchmark's +0.56.
- **Expiry weeks against other weeks:** over the whole sample, the mean return in expiry weeks is 0.4 bp a day lower, not higher.
- **After the source:** the edge is gone, and its sign has turned. From 2014 the rule lost 2.0% a year against bills, while the index held earned 8.0% a year over them. The harness's `after the source` check gives a Sharpe ratio of +0.01 against +0.80, both without the bill rate taken off.

**Up to 2013 the pattern has the shape that the paper reports.** The expiry week was better than the average week, and the week after was poor. But the gap was less than one standard error, even in the paper's own era. After 2013 both parts turned round. The later gap is 1.8 standard errors, so it is weak evidence that the week is now bad. It is no reason to trade the reverse: that would be a rule found after the test.

**March 2020 is part of it, not all of it.** The week of 16 March 2020 cost the index 14.2%, its worst expiry week. Without that week, the later gap is −5.4 bp a day (standard error 3.4), which is still negative.

**The call did not help.** I compared the index with `SPY`, dividends included, from 1993. The index less `SPY` earned less in expiry weeks than in other weeks, both to 2013 (by 0.9 bp a day, standard error 1.4) and after it (by 2.0 bp, standard error 1.5). So the sold call shows no sign of the gain from falling volatility and time value that the thesis expected. From 2014 most of the gap is in the stock itself: `SPY` alone was 5.3 bp a day lower in expiry weeks (standard error 4.4).

**My forecasts.** I expected the rule to hold the index on about 23% of days, which came true. I expected a small gain in the Sharpe ratio, which did not.

## What it had to do without

- **The source's stocks.** The paper studies stocks in the S&P 100 with much option trading. This tests an index of 500, so it does not refute the paper on its own stocks.
- **The full paper.** Only its abstract was read. The split at the end of 2013 is the date of publication, and not the end of its sample.
- **A call that stays near its strike.** The index sells a call once a month. By the expiry week it is often far from its strike, with little time value left.
- **An index that was live.** Cboe computed the early years of `CBOE-BXMD` later.
- **A roll cost for each month.** The harness charges one mean roll cost for 2008 to 2026, which is too low in a crisis, and probably too low for the 1980s and 1990s.
- **Twelve Mondays after a holiday.** When the Friday before the week is a holiday, the rule can only buy on the Monday. When the expiry moves to a Thursday, it buys on the Thursday before.

No dataset is recorded under `wanted`. The rule loses before costs since 2013, so better option prices would not change the verdict.

## Literature

This draw opens #4646, to review Stivers and Sun (2013). Carr and Wu (2009) has a review in `docs/literature/`.
