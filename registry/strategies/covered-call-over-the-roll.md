# Sell the call on the S&P 500 only over the monthly roll

Draw `draw-1230110214`: an explore draw for a weekly strategy in the options market. The draw suggested `CBOE-CLL`, `CBOE-BFLY`, `CBOE-CNDR`, `CBOE-VXTH` and `CBOE-BXM`. This unit uses `CBOE-BXM`. This thesis was written before any test.

## The claim

One-month options lose value over the monthly expiry's Friday and the Monday after it, and gain a little in the rest of the month. So a seller of S&P 500 calls earns the premium over those two days. Stocks with a call sold only over the roll, and no call in the other weeks, earn more a unit of risk than stocks held alone.

## The mechanism

- **Sellers arrive together.** Covered-call writers' options expire on the third Friday. They sell new ones that day and on the next Monday. Garcia-Ares and Muravyev measure customers' order imbalance in options that are not expiring at about +1% on a normal day and −12% on that Monday.
- **Dealers lower the price.** Market makers have limited capital, so they take the options only at a lower price. An option sold before that Monday can be marked lower at its close.
- **Who loses.** The writers who sell on the Monday, at the depressed price. This rule is already short when they come.
- **Why it lasts.** The writers roll by the calendar, and not by price.

There are reasons to expect little:

- The paper studies options on single stocks. The buyers and sellers of S&P 500 index options are different, and their market is much deeper.
- The paper hedges the delta. An at-the-money covered call does not: it also has about half of the stock's exposure less than stocks alone. So the comparison with `SPY` carries the market's return in those weeks.
- `CBOE-BXM` sells its new call on the Friday morning. By then some of the Friday's price pressure may have passed.
- Each month's switch costs about as much as a small effect earns.

## The sources

- Garcia-Ares, P. A. and Muravyev, D. (2025). [Option returns: a tale of the expiration rollover day](https://fmai.memberclicks.net/assets/docs/Derivatives2025/GarciaAres.pdf). Working paper, version of 20 June 2025. This is the main source. Its option data run from January 1996 to **December 2021** (the sample end), and its order imbalances from May 2005. Delta-hedged call returns average −0.43% over the expiry's Friday and the Monday after, and +0.19% from the end of the month to the day before the expiry. It names the third Friday and "especially the following Monday". It tests no index option.
- Israelov and Nielsen (2015), `docs/literature/covered-calls-uncovered.md`: a covered call is part stock and part short volatility.
- `covered-call-expiry-week` (rejected) held `CBOE-BXMD` from the Friday before the expiry to the expiry's close, and bills in other weeks. It sold just before the Monday that this paper names. That unit's write-up computed returns by week of the cycle for `CBOE-BXMD`, and I read them before I wrote this. They include a stronger week after the expiry since 2014, for the index with its stocks. They do not isolate the Monday.

## What the dependency graph says

`registry/graphs/suggested-edges.json` names no edge for a Cboe index, and neither `CBOE-BXM` nor `SPY` has a report in `docs/tickers/`. This thesis uses no edge.

## The exact rule

- **Tickers:** `CBOE-BXM`, which holds the S&P 500 and sells a one-month at-the-money call each month, and `SPY`, which is the stocks alone. The paper finds the effect strongest for at-the-money and out-of-the-money options.
- **Signal:** `expiry` in `macro-calendar`'s `market.ahead`, the weekdays to the next monthly expiry. The dates are known at least a year ahead.
- **Condition:** at the start of each week, hold `CBOE-BXM` if `expiry` is from 1 to 5, so that the expiry falls in that week. Otherwise hold `SPY`.
- **Timing:** a weekly rule acts at the start of the week's first bar and fills at that bar's close. So it holds `CBOE-BXM` from the Monday's close of the expiry week to the next Monday's close. That span contains the whole Friday and Monday of the paper. It also contains the old call's last three days, which the paper does not cover. After a Monday holiday the fill is at Tuesday's close.
- **Parameters:** `near: 1` and `far: 5`, which are one week. None is tuned. One trial.
- **Benchmark:** `SPY` held. It is harder to beat than `CBOE-BXM`, which earns less than stocks because it holds less of them.

## The result expected, and what refutes it

- **Expected:** a return close to `SPY`'s, a slightly lower volatility, and a net Sharpe ratio 0.00 to 0.05 above `SPY`'s. The costs are about 0.8% a year. I think a rejection is more likely than not.
- **Refuted if any of these holds:**
  - The net Sharpe ratio is at or below `SPY`'s.
  - The sold call, measured as `CBOE-BXM` less `SPY` with its stock beta taken out, earns no more a day over the Friday and Monday of the roll than on other days.
  - The rule's mean excess over `SPY` after 2021 is at or below zero.
