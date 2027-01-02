# Sell the call on the S&P 500 only over the monthly roll

Draw `draw-1230110214`: an explore draw for a weekly strategy in the options market. The draw suggested `CBOE-CLL`, `CBOE-BFLY`, `CBOE-CNDR`, `CBOE-VXTH` and `CBOE-BXM`. This unit uses `CBOE-BXM`. This thesis was written before any test.

## In brief

- **Claim:** Selling a call on the S&P 500 only over the monthly option roll earns more a unit of risk than the stocks alone.
- **Rule:** Hold `CBOE-BXM` from the Monday of the expiry week to the next Monday, and `SPY` in other weeks.
- **Result:** Sharpe +0.37 against SPY's +0.53 from 2002 to 2026, with a drawdown of 58% against 55%; candidate.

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

## The test

`uv run python scripts/backtest.py covered-call-over-the-roll`, on 2026-12-30 UTC. It ran on daily bars from 2002-03-26 to 2026-12-29 (6,231 periods), with costs, the monthly roll cost and UK tax. One trial. Nothing in the rule changed after the thesis.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The label says only that the rule beats bills: the deflated Sharpe ratio is 0.967 against the level of 0.95. The rule always holds the S&P 500, so that is the stock market's return. The checks on what the call adds all fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.140 below `SPY`'s (one-sided p = 0.9999, 298 months).
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%. The alpha after the Fama–French five factors and momentum is −3.0% a year (standard error 0.8%).
- **Maximum drawdown:** 58.2%, over the cap of 50%.
- **Shared pool:** it does not qualify (p = 1.000).

| 2002 to 2026 | This rule, net | SPY held |
| --- | ---: | ---: |
| Total | +360% | +847% |
| Return a year | +6.4% | +9.5% |
| Volatility | 18.0% | 18.9% |
| Sharpe ratio | +0.37 | +0.53 |
| Max drawdown | −58.2% | −55.4% |

**The call lost money before costs.** These are my own computations from daily closes. They chose nothing in the rule. The sold call is `CBOE-BXM` less 0.66 times `SPY`, its beta over the sample. Each figure is a mean daily return in basis points, with its simple standard error in brackets.

| Days | 2002 to 2026 | 2002 to 2021 | 2022 to 2026 |
| --- | ---: | ---: | ---: |
| The expiry's Friday | −11.4 (2.4) | −12.0 (2.7) | −9.4 (5.4) |
| The session after it | +1.7 (1.4) | +2.5 (1.7) | +0.2 (1.9) |
| Both | −4.9 (1.4) | −4.7 (1.6) | −4.6 (2.9) |
| Tuesday to Thursday of the expiry week | −2.0 (1.5) | −2.8 (1.7) | +0.5 (3.2) |
| All days but the Friday and the session after | +0.3 (0.5) | +0.2 (0.5) | +0.9 (1.0) |

The two shorter spans use their own betas, 0.67 and 0.59.

**Did the thesis hold? No.** All three of its tests refute it:

- **The Sharpe ratio:** +0.37 is below `SPY`'s +0.53.
- **The roll days against other days:** the sold call earned 5.2 bp a day less over the Friday and the session after (standard error 1.5), not more.
- **After the source's sample:** from 2022 the rule's mean excess over `SPY` is −0.007% a day. The harness's `after the source` check gives a Sharpe ratio of +0.61 against +0.67.

**The Monday has the paper's sign, and is too small.** The seller gained 1.7 bp in the session after the expiry, 1.2 standard errors from zero. The paper calls that day the stronger one.

**The Friday has the opposite sign.** The loss is 4.8 standard errors from zero. On that day the index settles its old call and sells a new one, so its return is not that of one option held through the day, which is what the paper measures. Our data has only closes, so this test can't say which part of the day loses.

**Costs were not the cause.** They took about 1.0% a year, a little above the 0.8% that I expected. Without them the rule's mean return was still about 2.4 percentage points a year below `SPY`'s.

**My forecasts.** I expected a rejection of the thesis to be more likely than not, which came true. I expected a return close to `SPY`'s, which did not.

## What it had to do without

- **Options on single stocks.** The paper studies those. This tests one index, so it does not refute the paper.
- **A hedged call.** The rule gives up about a third of the stock's exposure in its weeks. The table above takes that out with one fixed beta, but the call's true delta changes each day.
- **An option already sold before the Friday.** A copy of the paper's trade would sell the next month's call on the Thursday. `CBOE-BXM` can't do that.
- **Prices within the day.** They would show where the Friday's loss comes from.

No dataset is recorded under `wanted`, because this rule loses before costs and better quotes would not save it. The Friday's loss was found after the test. A rule that avoids it would be a new trial in this family, and would carry that hindsight.

## Literature

This draw opens #4986, to review Garcia-Ares and Muravyev (2025). Israelov and Nielsen (2015) has a review in `docs/literature/`.
