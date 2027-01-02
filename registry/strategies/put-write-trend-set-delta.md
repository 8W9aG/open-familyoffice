# Put-writing on the S&P 500, with its stock exposure set by the trend

Draw `draw-1227203035`: a revise draw for a weekly strategy in the options market. It revises `put-write-delta-hedged`, as a new trial of the family of `put-write-variance-managed`. I commit this thesis before any test.

## In brief

- **Claim:** A put seller who hedges the put's delta should let the 12-month trend choose how much stock to hold.
- **Rule:** Hold `CBOE-PUT` at 100%, and each week hold `SPY` at a target less the put's delta: one half in an uptrend, else zero.
- **Result:** Sharpe +0.56 against CBOE-PUT's +0.53 from 2008 to 2026, with a drawdown of 20% against 37%; candidate.

## What failed in the unit that it revises

`put-write-delta-hedged` held `CBOE-PUT` all the time, and each week traded `SPY` to bring the book's stock exposure back to one half. Its net Sharpe ratio was +0.47 against +0.52 for `CBOE-PUT` held. Its write-up and those of its two successors give these reasons:

- **The estimate of the delta was too extreme.** It came from five daily returns. `put-write-model-delta-hedged` replaced it with the Black–Scholes delta, and that removed most of the drift. This rule keeps that delta.
- **The short sold stock before stock rose.** The hedge opened a short after each fall of a few weeks, in any market. With the model delta, the short still took 0.6% a year from the book.
- **It was a poor defence in a long fall.** Each roll sets the strike to the new, lower index, and the delta back to one half. So the book began each month of 2008 with the same half in stock. The drawdown with the model delta was 35.0%, against 32.1% for a constant share of `CBOE-PUT` with the same volatility.

The last two have one cause: the target. The hedge always returns to one half in stock. That is the delta of a new option, and no view on stock chose it.

## The claim

Hold `CBOE-PUT` all the time, hedge its delta at the model's value, and let the 12-month trend of `SPY` choose the stock exposure: one half in an uptrend, and none in a downtrend. This earns a higher net Sharpe ratio than `CBOE-PUT` held alone, with a much smaller maximum drawdown.

## The mechanism

A cash-secured put holds two things that earn a premium: stock, and short volatility. Israelov and Nielsen (2015) separate them, and find that a third part, the drift of the delta, earns nothing. Once the delta is hedged, the seller can choose the stock exposure apart from the option. The family's rules never did. They cut the whole position, and lost the option's premium with the stock risk, or they returned to one half in all markets.

- **Short volatility** pays the seller because buyers of puts pay for insurance. The seller keeps the put in each week, and more so in a downtrend, when insurance is dear.
- **Stock** pays a premium on average, but its long falls last many months. Moskowitz, Ooi and Pedersen (2012) find that the sign of a market's last 12 months predicts its next month. Their reason is that investors react slowly to news and then follow each other. Those who sell late in a long fall lose to a rule that sold early.

In a downtrend the rule holds a put with its whole delta sold. In an uptrend, a fall of a few weeks still opens a short, but only of the put's extra delta.

**The case against it.**

- **The trend may not predict.** Huang, Li, Wang and Zhou (2020) find that the 12-month return rarely predicts the next month, asset by asset. They trace the profits of the rule to differences in mean returns.
- **It is late at a turn.** The 12-month return is still below zero when a market rebounds, as in the spring of 2009. The whole-delta short then costs the most.
- **The option may pay nothing after costs.** `covered-call-short-volatility` sold `SPY` against `CBOE-BXM` at a fixed share from 2002 to 2026, and earned less than bills. In a downtrend this rule holds nearly that book, with a better hedge.
- **Few downtrends.** Since 2007 there are perhaps four. A gain can come from 2008 alone.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). It is the main source. It tests a covered call, which holds nearly the same position as a cash-secured put with one strike and expiry. Its target is always one half.
- **Moskowitz, T., Ooi, Y. H. and Pedersen, L. H. (2012).** Time series momentum. *Journal of Financial Economics* 104(2). Reviewed in `docs/literature/time-series-momentum.md`. Its sample ends in 2009. It gives the 12-month window.
- **Huang, D., Li, J., Wang, L. and Zhou, G. (2020).** Time Series Momentum: Is It There? Reviewed in `docs/literature/time-series-momentum-is-it-there.md`. It is the critique.

No source tests the two together. That is this draw's own idea.

**Hindsight.** I read the results of the family's seven trials before this thesis, on the same years. I know that 2008 was a long fall in which a trend rule was out of stock, and that the hedge at one half lost 28.6% in that autumn. So no year is out of sample for me. The split at 2014 is only out of the main source's sample.

## What the dependency graph says

Neither `registry/graphs/all.json` nor `registry/graphs/suggested-edges.json` has an edge that names `SPY` or a `CBOE-` ticker, and neither `CBOE-PUT` nor `SPY` has a report in `docs/tickers/`. So this thesis uses no edge from the graph.

## The exact rule

- **Tickers:** `CBOE-PUT` and `SPY`. **Benchmark:** `CBOE-PUT` bought and held.
- **Rebalance:** weekly, on daily bars.
- **`CBOE-PUT`:** always 100% of capital.
- **The delta, δ:** as in `put-write-model-delta-hedged`, with no change. δ = 1 / (1 + e^(1.702 d)), with d = ln(S / K) / (σ√T). K is `SPY`'s close on the latest monthly expiry, T is the weekdays to the next expiry over 252, and σ is the last `VIXCLS` over 100.
- **The target, τ:** 0.5 if `SPY`'s return over the last 252 bars, dividends included, is above zero. Otherwise 0.
- **`SPY`:** τ − δ of capital. In an uptrend that is long above the strike and short below it. In a downtrend it is a short of the whole delta.
- **Parameters:** `trend: 252` is the paper's 12 months. The target of 0.5 is the revised unit's, and 0 is no stock. I tune none of them, and this draw will try no other value.

## The result expected, and what refutes it

I expect a volatility of 8% to 11% and a drawdown of 15% to 25%. I expect a net Sharpe ratio 0.05 to 0.20 above that of `CBOE-PUT` held. I give the claim about an even chance. I don't expect `paper trade`, because about 20 years hold too few downtrends.

The thesis is refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held, in the harness's table.
- The monthly Sharpe ratio over bills is at or below that of `CBOE-PUT` held.
- The maximum drawdown is at or above 27.0%, that of the revised unit.
- The Sharpe ratio is at or below that of `CBOE-PUT` held after 2014, the end of the main source's sample.
- The Sharpe ratio over bills is at or below that of the target alone: half in `SPY` in an uptrend and bills otherwise, with no option. The put would then add nothing to a trend rule.

## The test

I ran `uv run python scripts/backtest.py put-write-trend-set-delta` on daily bars from 2008-01-08 to 2026-12-24 (4,772 periods, 228 months), with costs, the monthly roll cost, the borrow fee and the financing of the long. It is trial 8 of its family. I then reran the seven earlier members, each as of its record's time, so that each record counts eight trials. No verdict changed.

**Two earlier runs had a fault in the spec, not in the rule.** I saw their results before the final run. Each was a `candidate`, and in each the Sharpe ratio after 2014 was below the benchmark's.

- **The first run** held `SPY` alone for most of 2007. `CBOE-PUT` did not yet have the 252 bars on which the spec reads the trend. It gave +0.54 against +0.52. Now neither ticker is held until `CBOE-PUT` has those bars, so the test starts in 2008.
- **The second run** read the trend from `SPY`'s price without its dividends. The rule above includes them. It gave +0.58 against +0.53. The final spec follows the rule, and its result is a little worse.

No parameter changed, and the rule above is as I committed it.

I rebuilt the hedge from the stored prices, the VIX and the expiry calendar, with no code from the interpreter. The gross exposure in the record agrees with it, to within 0.01, at 98.9% of the weekly rebalances. This check found the fault of the second run.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The deflated Sharpe ratio passes, at 0.983 over 8 trials against the level of 0.95. That check compares the rule with bills. The checks on what the rule adds fail:

- **Excess after costs:** the monthly Sharpe ratio over bills is 0.008 above that of `CBOE-PUT` held (one-sided p = 0.43).
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Pool:** the rule does not qualify for the shared pool. Its exposure-matched p is 0.84. That test counts a short in `SPY` as more exposure, so it is a poor measure of a hedge.

| 2008 to 2026 | This rule | CBOE-PUT held |
| --- | --- | --- |
| Total | +208.8% | +254.7% |
| Return a year | +6.1% | +6.9% |
| Volatility | 9.6% | 14.0% |
| Sharpe ratio | +0.56 | +0.53 |
| Max drawdown | −20.3% | −37.2% |

The figures are net of costs and before UK tax. The harness's tax rules don't cover short positions, so the verdict's excess over the benchmark is before tax too. Costs took 10.7% of starting capital over the run, and financing took 5.9%.

- **Factors:** the alpha after the Fama–French five factors and momentum is +1.0% a year (standard error 1.5%).
- **After the source's sample:** from 2015, the harness gives a Sharpe ratio of +0.78 against +0.84. Up to 2014 it is +0.65 against +0.46. These split figures don't subtract the bill rate.

**Did the thesis hold?** No. Two of its five refutations came true:

- After 2014, the Sharpe ratio is below that of `CBOE-PUT` held.
- The target alone did as well or better with no option. Half in `SPY` in an uptrend, and bills otherwise, has a Sharpe ratio over bills of 0.56 before costs, against 0.52 for this rule after costs. The dividend tax that the harness charges would take the 0.56 to about 0.55.

The other three did not. The Sharpe ratio and the monthly Sharpe ratio are above the benchmark's, but by almost nothing. The drawdown is below 27.0%, and it and the volatility are in the ranges that I expected. In daily returns over bills, the gain in the Sharpe ratio over `CBOE-PUT` is 0.07, with a standard error of 0.15 (a bootstrap of the paired returns in blocks of 63 days).

## What the trend did

The figures below are my own computations from the records and the stored prices, on the days of this test, over bills, as mean daily returns times 252. They chose nothing in the rule.

| Book | Return over bills, a year | Volatility | Sharpe ratio | Max drawdown |
| --- | --- | --- | --- | --- |
| This rule | 4.9% | 9.6% | 0.52 | −20.3% |
| `put-write-model-delta-hedged`, target always one half | 6.3% | 11.8% | 0.53 | −35.0% |
| `put-write-delta-hedged`, the revised unit | 5.0% | 11.3% | 0.44 | −27.0% |
| `CBOE-PUT` held | 6.2% | 14.0% | 0.44 | −37.2% |
| The target alone, before costs | 4.0% | 7.2% | 0.56 | −16.5% |
| `CBOE-PUT` with its whole delta sold, before the hedge's costs | 1.1% | 4.7% | 0.24 | −16.3% |

**The trend bought a smaller drawdown and paid for it in return.** Against the same hedge with a fixed target, the Sharpe ratio is 0.02 lower (standard error 0.13), so the trend added nothing to it. `SPY` was in a downtrend on 863 of the 4,772 days, in five spells of more than 15 days:

| Downtrend | Days | SPY | This rule less the fixed target |
| --- | --- | --- | --- |
| January 2008 to October 2009 | 435 | −14.2% | +3.7% |
| January to March 2016 | 48 | +7.1% | −3.5% |
| December 2018 to February 2019 | 37 | +6.6% | −3.2% |
| March to April 2020 | 24 | +18.1% | −9.2% |
| June 2022 to May 2023 | 226 | +2.6% | −0.3% |

The third column is `SPY`'s total return, with dividends. The last column is a sum of daily differences. Only 2008 gained, and I knew that before the thesis.

- **It worked in the long fall.** From 2 September to 20 November 2008 the rule lost 7.5%, against 28.6% with the fixed target and 33.2% for `CBOE-PUT`.
- **It was late at each turn.** From 10 March to the end of 2009 it made 7.5%, against 36.8% and 50.0%. The Covid crash began in an uptrend, so the rule lost 17.0% in it. The rule acted on the downtrend from 17 March 2020, days before the low, and sold the put's delta into the rebound. The thesis names this case.

**The option added little.** With its whole delta sold, `CBOE-PUT` earned 1.1% a year over bills (standard error 1.1%), before the hedge's costs. In downtrends it earned 0.2% a year (standard error 4.1%). The thesis expected the seller's pay to be highest there. Israelov and Nielsen find a Sharpe ratio of 0.98 for this part before costs, and a return of 1.9% a year. Here it is 0.24. My figure includes the roll's cost, a weekly hedge and the VIX in place of the put's own volatility, so it does not refute theirs.

A constant 69% in `CBOE-PUT` has the rule's volatility, and a drawdown of 26.3% against the rule's 20.3%. That figure leaves out the costs of rebalancing.

**By span.** Each cell gives the Sharpe ratio over bills from daily returns, times √252, then the drawdown.

| Span | This rule | Fixed target | CBOE-PUT held |
| --- | --- | --- | --- |
| 2008 to 2009 | −0.08, −15.9% | −0.13, −35.0% | +0.05, −37.2% |
| 2010 to 2014 | +0.81, −13.4% | +0.96, −13.4% | +0.76, −14.7% |
| 2015 to 2019 | +0.59, −10.1% | +0.68, −12.9% | +0.56, −15.6% |
| 2020 to 2026 | +0.44, −20.3% | +0.58, −20.3% | +0.47, −28.9% |
| All | +0.52, −20.3% | +0.53, −35.0% | +0.44, −37.2% |

So the limit of this family is not the target of the hedge. It is the small pay for the option once its stock is hedged. More rules for the hedge on these years are unlikely to change that.

## What it had to do without

- **The put's own strike, volatility and delta.** The strike is `SPY`'s close on the day of the roll, and the volatility is the VIX, which FRED posts one business day late. Option chains would give all three (`cboe-spx-option-chains-1990` under `wanted`).
- **More downtrends.** The sample has one long one. Prices of the index before 2007 would add that of 2000 to 2002.
- **A hedge inside the week, and a roll cost for each month.** `roll_bps` is one mean of 2008 to 2026, so it is too low in a crisis.
- **The full cost of a short's dividends.** The harness nets the withheld tax from `SPY`'s dividends on a short too, but a real short pays the full dividend. This favours the rule, and more so in a downtrend, when the short is large.

## Literature

All three sources have their reviews in `docs/literature/`, so this draw opens no literature issue.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **candidate**. The return a year went from +6.13% to +6.07%, and the daily Sharpe ratio over bills went from +0.564 to +0.558. The figures above, other than those in the summary, are from earlier runs.
