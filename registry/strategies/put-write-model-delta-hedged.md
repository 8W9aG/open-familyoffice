# Put-writing on the S&P 500, hedged at the put's model delta

Draw `draw-1225215448`: a revise draw for a weekly strategy in the options market. It revises `put-write-delta-hedged`, as the seventh trial of the family of `put-write-variance-managed`. I commit this thesis before any test.

## In brief

- **Claim:** A put seller should hedge the drift of the put's delta at its model delta, not at an estimate from five returns.
- **Rule:** Hold `CBOE-PUT` at 100%, and each week hold `SPY` at 0.5 less the put's Black–Scholes delta, long or short.
- **Result:** Sharpe +0.57 against CBOE-PUT's +0.52 from 2007 to 2026, with a drawdown of 35% against 37%; candidate.

## What failed in the unit that it revises

`put-write-delta-hedged` held `CBOE-PUT` all the time, and each week traded `SPY` to bring the book's stock exposure back to one half. Its net Sharpe ratio was +0.47 against +0.52 for `CBOE-PUT` held. Its write-up gives three reasons:

- **The estimate of the delta was too extreme.** It was the volatility of `CBOE-PUT` over that of `SPY`, on five daily returns. In the fifth of the days with the lowest estimates, the mean estimate was 0.13 and the beta that followed was 0.42. In the highest fifth, they were 0.89 and 0.79.
- **The estimate was old after a roll.** Each month's new put has a delta of about 0.5, but the five returns still came from the old put.
- **The short sold stock before stock rose.** The next trial, `put-write-hedged-while-vix-rises`, gated the short on the VIX. Its gain was too small to tell from zero. Its write-up says that another gate is unlikely to settle it, and that the next step is the option's own delta.

This revision changes one thing: how the rule finds the delta.

## The claim

Hold `CBOE-PUT` all the time. Each week, hedge the drift of its delta from one half, with the delta that the Black–Scholes model gives from the put's own strike, its days to expiry and the VIX. This removes more of the drift than the estimate from five returns. It earns a higher net Sharpe ratio than `CBOE-PUT` held alone, with a smaller maximum drawdown.

## The mechanism

The index sells a put at the money on each third Friday and holds it to the next one. So its strike is close to the index's level on that day, and its expiry is public. With the VIX as the volatility, these give the delta with no returns at all. The delta is 0.5 on the day of a roll, and it moves only when the index leaves the strike or when time passes.

The buyer of the put pays the seller for the risk of volatility and jumps. Nobody pays for the drift of the delta, which Israelov and Nielsen (2015) find to be 26% of a covered call's risk, with a return that can't be told from zero. A hedge at the right delta removes that part and keeps the paid one. A hedge at a noisy delta adds a random position in stock, which has a cost and no return.

**The case against it.**

- **A better delta may make a losing trade more exact.** The hedge is still short after a fall and long after a rise. In this sample, stock rose after falls. If the drift was paid, a better hedge loses it more surely.
- **The hedge is weekly.** Near expiry, the delta of a put close to its strike can cross from 0 to 1 in days. A delta that is right on Friday can be wrong on Wednesday.
- **The VIX is not the put's own volatility.** It averages all strikes at 30 days. FRED posts it one business day late.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). It hedges a covered call each day at its Black–Scholes delta, to a target of 0.5, before costs. By put-call parity, a covered call and a cash-secured put with one strike and expiry hold nearly the same position.
- **Derman, E. and Miller, M. B. (2016).** The Volatility Smile. Reviewed in `docs/literature/volatility-smile.md`. With a skew, the delta under local volatility differs from the Black–Scholes delta: 0.46 against 0.54 for its one-year example. So the model's delta is itself an approximation.

**Hindsight.** I read the results of the family's six trials before this thesis, on the same years. I know that stock rose after the falls that opened the short, and that the hedge gained in 2008 and in March 2020. So no year is out of sample for me. The split at 2014 is only out of the paper's sample.

## What the dependency graph says

Neither `registry/graphs/all.json` nor `registry/graphs/suggested-edges.json` has a `CBOE-` ticker, and neither `CBOE-PUT` nor `SPY` has a report in `docs/tickers/`. So this thesis uses no edge from the graph.

## The exact rule

- **Tickers:** `CBOE-PUT` and `SPY`. **Benchmark:** `CBOE-PUT` bought and held.
- **Rebalance:** weekly, on daily bars.
- **`CBOE-PUT`:** always 100% of capital.
- **The strike, K:** `SPY`'s close on the latest monthly expiry, from `market.expiry` in `macro-calendar`. The rule looks for it in the last 17 bars, and then in the last 26. Two expiries are never fewer than 17 sessions apart, so the first window holds one at most.
- **The time left, T:** the weekdays to the next expiry, from `market.ahead`, at least 1, over 252.
- **The delta:** δ = N(−d), with d = ln(S / K) / (σ√T). S is `SPY`'s last close, and σ is the last `VIXCLS` over 100. This leaves out the model's small term in σ²T/2, so that a put at the money has a delta of exactly 0.5. The grammar has no normal distribution, so N(x) is 1 / (1 + e^(−1.702x)), which is within 0.01 of it.
- **`SPY`:** 0.5 − δ of capital: short when S is below K, and long when it is above. The long is bought with borrowed cash.
- **Parameters:** the target of 0.5 is the revised unit's. The others are conventions or facts of the calendar. I tune none of them, and this draw will try no other value.

## The result expected, and what refutes it

I expect the beta of the book to be closer to 0.5 in each fifth of the estimated delta than the revised unit's, which ran from 0.80 to 0.35. I expect a volatility of 9% to 11%, and a drawdown below 30%. I expect a Sharpe ratio close to that of `CBOE-PUT` held, and I give the claim less than an even chance. I don't expect `paper trade`.

The thesis is refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held, in the harness's table.
- The monthly Sharpe ratio over bills is at or below that of `CBOE-PUT` held.
- The maximum drawdown is not smaller than that of `CBOE-PUT` held.
- The Sharpe ratio is at or below that of `CBOE-PUT` held after 2014, the end of the paper's sample.
- The volatility that a constant beta to `SPY` does not explain is at or above that of `CBOE-PUT` held, 6.1% a year. The hedge would then not have removed the drift.

## The test

I ran `uv run python scripts/backtest.py put-write-model-delta-hedged` on daily bars from 2007-02-13 to 2026-12-24 (4,999 periods, 239 months), with costs, the monthly roll cost, the borrow fee and the financing of the long. It is trial 7 of its family. I then reran the six earlier members, each as of its record's time, so that each record counts seven trials. No verdict changed.

**Two earlier runs had a fault in the spec, not in the rule.** I saw their results before the final run.

- **The first run** held `SPY` alone from 1993 to 2007, because the spec could act before `CBOE-PUT` had prices. Its verdict was `rejected`, on a book that the thesis does not describe.
- **The second run** still held `SPY` alone for some weeks in January and February 2007. `CBOE-PUT` did not yet have the 26 bars in which the spec looks for the strike.

The final spec gives `SPY` no score until `CBOE-PUT` has those bars. The second run and the final run give the same Sharpe ratios to two decimals: +0.57 against +0.52. No parameter changed.

I rebuilt the hedge from the stored prices, the VIX and the expiry calendar, with no code from the interpreter. The gross exposure in the record agrees with it, to within 0.01, at 98.9% of the weekly rebalances. The median difference is below 0.0000001.

## The result

**Verdict: `candidate`. The thesis is not refuted, but its gain is too small to tell from zero.** The deflated Sharpe ratio passes, at 0.990 over 7 trials against the level of 0.95. That check compares the rule with bills. The checks on what the hedge adds fail:

- **Excess after costs:** the monthly Sharpe ratio over bills is 0.018 above that of `CBOE-PUT` held (one-sided p = 0.30).
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Pool:** the rule does not qualify for the shared pool. Its exposure-matched p is 0.82. That test counts a short in `SPY` as more exposure, so it is a poor measure of a hedge.

| 2007 to 2026 | This rule | CBOE-PUT held |
| --- | --- | --- |
| Total | +293.2% | +271.3% |
| Return a year | +7.1% | +6.8% |
| Volatility | 11.8% | 13.8% |
| Sharpe ratio | +0.57 | +0.52 |
| Max drawdown | −35.0% | −37.2% |

The figures are net of costs and before UK tax. The harness's tax rules don't cover short positions, so the verdict's excess over the benchmark is before tax too. Costs took 11.9% of starting capital over the run.

- **Factors:** the alpha after the Fama–French five factors and momentum is −0.1% a year (standard error 1.0%).
- **After the source's sample:** from 2015, the harness gives a Sharpe ratio of +0.91 against +0.84. Up to 2014 it is +0.51 against +0.47. These split figures don't subtract the bill rate.

**Did the thesis hold?** None of its five refutations came true. The Sharpe ratio, the monthly Sharpe ratio and the Sharpe ratio after 2014 are all above those of `CBOE-PUT` held. The drawdown is smaller, and the drift is mostly gone. But in daily returns over bills, the gain in the Sharpe ratio is 0.08, with a standard error of 0.09 (a bootstrap of the paired returns in blocks of 63 days). I knew the family's results on these years, so this is weak evidence.

**Two of my forecasts were wrong.** I expected a drawdown below 30%, and it was 35.0%. I expected a volatility of 9% to 11%, and it was 11.8%.

## What the model delta did

The figures below are my own computations from the record and the stored prices, over bills, as mean daily returns times 252. They chose nothing in the rule.

**It removed most of the drift.** The table groups the days by the delta that set the hedge. A perfect hedge gives one beta in each row of the last column. The revised unit's own estimates gave betas from 0.80 to 0.35.

| Model delta, mean of the group | Beta of CBOE-PUT on those days | Beta of this rule on those days |
| --- | --- | --- |
| 0.11 | 0.23 | 0.63 |
| 0.33 | 0.41 | 0.59 |
| 0.49 | 0.56 | 0.58 |
| 0.54 | 0.62 | 0.57 |
| 0.77 | 0.84 | 0.51 |

The volatility that a constant beta to `SPY` does not explain is 4.5% a year, against 6.1% for `CBOE-PUT` held and 6.3% for the revised unit. So the failure of the revised unit came at least in part from its estimate, and not only from the weekly hedge.

**The hedge earned nothing, and it cost nothing.**

| The hedge | Days | SPY, a year | Standard error | What the hedge added to the book, a year |
| --- | --- | --- | --- | --- |
| Short `SPY` (delta above 0.5) | 1,427 | +16.9% | 10.9% | −0.6% |
| Long `SPY` (delta below 0.5) | 2,427 | +6.6% | 5.0% | +0.6% |
| None (the week after a roll) | 1,139 | +10.0% | 8.6% | 0.0% |

The hedge earned 0.4% a year before costs (standard error 1.2%). The book's mean return over bills equals that of `CBOE-PUT` held. So the whole gain in the Sharpe ratio is lower volatility at the same return. This is what Israelov and Nielsen say of the drift: it is risk with no reliable pay.

**It is a poor defence in a long fall.** Each roll sets the strike to the new, lower index and the delta back to one half. So the rule starts each month with no short.

| Span | This rule | Revised unit | CBOE-PUT held |
| --- | --- | --- | --- |
| 2 September to 20 November 2008 | −28.6% | −16.6% | −33.2% |
| 20 February to 23 March 2020 | −19.6% | −18.7% | −28.9% |
| 24 March to 8 June 2020 | +26.5% | +14.2% | +20.7% |
| 3 January to 12 October 2022 | −18.2% | −18.8% | −13.7% |

The revised unit lost less in 2008 because its estimate was too extreme, which made its short larger. A constant 85% in `CBOE-PUT` has this rule's volatility, and a drawdown of 32.1%, which is smaller than the rule's 35.0%. That figure leaves out the costs of rebalancing. So the rule is no better than a smaller position as a limit on the drawdown.

**By span.** Each cell gives the Sharpe ratio over bills from daily returns, times √252, then the drawdown.

| Span | This rule | Revised unit | CBOE-PUT held |
| --- | --- | --- | --- |
| 2007 to 2009 | −0.10, −35.0% | +0.16, −27.0% | +0.06, −37.2% |
| 2010 to 2014 | +0.96, −13.4% | +0.48, −16.9% | +0.76, −14.7% |
| 2015 to 2019 | +0.68, −12.9% | +0.62, −11.3% | +0.56, −15.6% |
| 2020 to 2026 | +0.57, −20.3% | +0.48, −20.4% | +0.47, −28.9% |
| All | +0.51, −35.0% | +0.43, −27.0% | +0.43, −37.2% |

The rule was ahead of `CBOE-PUT` in the three spans from 2010, and behind it from 2007 to 2009.

## What it had to do without

- **The put's own strike and volatility.** The strike is `SPY`'s close on the day of the roll, and the index's own strike can differ from that level. The volatility is the VIX of two sessions before the trade, because FRED posts it one business day late. Option chains would give the quoted delta (`cboe-spx-option-chains-1990` under `wanted`).
- **A hedge inside the week.** In the last days before an expiry, the delta moves fast. The volatility that the beta does not explain is highest then.
- **Prices before 2007, and a roll cost for each month.** `roll_bps` is one mean of 2008 to 2026, so it is too low in a crisis.
- **The full cost of a short's dividends.** The harness nets the withheld tax from `SPY`'s dividends on a short too, but a real short pays the full dividend. This favours the rule a little.

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue.
