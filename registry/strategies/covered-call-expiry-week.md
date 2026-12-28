# Covered calls on the S&P 500, held only in the week of the monthly option expiry

Draw `draw-1228030319`: an explore draw for a daily strategy in the options market. The draw suggested `CBOE-CLL`, `CBOE-BFLY`, `CBOE-CNDR`, `CBOE-VXTH` and `CBOE-BXM`. About 50 units already time Cboe's option indices, by volatility, credit, trend or FOMC dates. None times them by the options' own expiry. This thesis was written before any test.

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
