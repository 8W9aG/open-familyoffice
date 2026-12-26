# Sell the put only while it is dear and the VIX curve slopes up, else hold half in stocks

Draw `draw-1226183825`: a revise draw for `iron-condor-dear-in-contango`, a monthly strategy in the options market. I commit this thesis before any test. It is the sixth trial of the `cboe-cndr-variance-premium` family.

## In brief

- **Claim:** Selling a put on stocks only while it is dear in a rising VIX curve, and holding half in stocks otherwise, beats selling it always.
- **Rule:** Each month, hold `CBOE-PUT` while the VIX is above `SPY`'s 21-day volatility and below `VXVCLS`, else half in `SPY`.
- **Result:** Sharpe +0.62 against CBOE-PUT's +0.52 from 2008 to 2026, with a drawdown of 27% against 37%; rejected.

## The claim

At the start of each month, sell a one-month at-the-money put on the S&P 500 (`CBOE-PUT`) only when two conditions hold. The VIX is above the volatility that `SPY` realised over the last 21 trading days, and the VIX is below the three-month index `VXVCLS`. Otherwise, sell no option. Hold 50% in `SPY` and 50% in Treasury bills, which is about the stock exposure of the put on the day that it is sold. After costs, this earns a higher Sharpe ratio than `CBOE-PUT` held all the time, with a smaller maximum drawdown.

## What failed in the parent, and what this changes

`iron-condor-dear-in-contango` held the copied iron condor while both conditions were true, and bills otherwise. It returned +0.9% a year against +1.5% for bills, and was rejected. Its write-up names the faults:

- **The condor has no premium to time.** On the days that the rule held it, the condor lost 0.2% a year to bills. The rule buys the two far options, which are the dearest part of the smile, and trades four options at each roll for 4.9 basis points. Four trials with four gates did not mend this, so a fifth gate would not either.
- **Leaving for bills gives up the rebound.** The curve inverts after a fall. Its write-up warned that the rule then holds no position that gains from a recovery.

So this revision keeps both conditions, their window and the monthly horizon. It changes what is held:

- **While both conditions are true,** `CBOE-PUT` replaces `CBOE-CNDR`. It sells one option for 1.7 basis points a roll, and buys no far options.
- **Otherwise,** half in `SPY` replaces bills. The stock exposure is then about level, and the conditions decide only whether the option is sold.

## The mechanism

- **Two parts of a put-write.** A sold at-the-money put is about half a share of the index plus a short position in volatility. The first part earns the stock premium. The second earns the variance premium, and loses when stocks move more than the option's price allowed for.
- **When the second part should pay.** Investors who want protection pay more for it than it turns out to be worth. The seller keeps that gap when the price is above the volatility at hand, and when the market does not expect more trouble in the next month than in the next three.
- **When it should not.** With the curve inverted, or with realised volatility above the VIX, large moves are under way. A put sold then loses its stock exposure after a sharp rise and gains it after a sharp fall. Half in stocks keeps the same share of both.
- **Who loses.** The buyers of puts in calm months lose the premium. In turbulent months, the other side is the investor who sells puts all the time and so buys high and sells low.

Against it:

- **The put is dearest in a panic.** After a crash, the premium taken is large, and an actual recovery may be slow enough for the seller to keep it all.
- **The conditions are read at the start of the month,** but the index sells its put on the third Friday. So the rule often enters a put that is two weeks old, whose exposure is no longer one half.
- **A shock in the middle of the month** finds the rule short of the put.
- **Half in stocks still falls in a crash.** The rule gives up the safety of bills that the parent had, so its drawdown can be larger than that of the rules that leave for bills.

## The sources

- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. *Review of Financial Studies* 22(3). Its review is `docs/literature/variance-risk-premiums.md`. It is the main source, as in the parent. Its S&P 500 sample ends on 2003-02-28, and it was published online on 2008-04-10. It finds a large premium for the seller of S&P 500 variance. It tests no put-write and no gate.
- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. Its review is `docs/literature/covered-calls-uncovered.md`. It splits a covered call into stock exposure, a short-volatility part, and a drift of the exposure that adds risk with little return. By put-call parity, a put-write has the same parts.
- **Bollerslev, T., Tauchen, G. and Zhou, H. (2009).** Expected Stock Returns and Variance Risk Premia. Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It measures the premium as the first condition does.

**Hindsight.** This is not independent evidence. Before I wrote this, I read the summaries of the family, and of the rules that hold `CBOE-PUT` or `CBOE-BXM` on one gate. I know these facts from the same years:

- `put-write-vix-curve` used the second condition each day and left for bills. It reached a Sharpe ratio of +0.60 against +0.52 for `CBOE-PUT`. `CBOE-PUT` still earned 7.6% a year over bills on the inverted days, with a standard error of 18%. So the curve told risk, and not a loss.
- `put-write-variance-premium` used the first condition each week and left for bills. It reached +0.61 against +0.51.
- `covered-call-near-high-level-beta` held a level 62% in stocks in place of a sold call after a fall. It gained 0.03 in Sharpe ratio, and nearly all of that came from 2020.

So I expect a gain in risk. What no unit has tested is whether half in stocks is better than the put in the months when either condition fails. I have computed no return of that.

## What the dependency graph says

`CBOE-PUT` and `SPY` have no report in `docs/tickers/`. Neither the current graph nor the suggested edges of the build as of 2020-01-01 has an edge onto `CBOE-PUT`. The thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-PUT` and `SPY`. Benchmark: `CBOE-PUT` bought and held, because it has about the same stock exposure and always sells the put. The parent's benchmark was bills. A rule that holds stocks would beat bills with no skill in the conditions.
- Rebalance: monthly, on daily bars.
- Conditions: `VIXCLS` is above 100 × √252 times the standard deviation of `SPY`'s last 21 daily returns, and `VIXCLS` is below `VXVCLS`. FRED's values are read as known then.
- Both true: 100% in `CBOE-PUT`. Otherwise: 50% in `SPY`, and the rest in bills.
- Parameters: `window: 21` and `annual: 1587.45`, as in the parent. `half: 0.5` is the size of the delta of an at-the-money put, and it is not fitted. This draw will try no other value.
- Costs: the registry's spread of each ticker, and the roll cost of `CBOE-PUT`.
- Family: `cboe-cndr-variance-premium`.

## The result expected, and what refutes it

Expected: the put is sold in 70% to 80% of months, as the parent held its condor for 77% of days. The Sharpe ratio is 0 to 0.10 above that of `CBOE-PUT`, and the drawdown a few points smaller. With six trials in the family, the deflated Sharpe ratio may fail.

Refuted if any of these is true, after costs and on the same days:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held.
- The maximum drawdown is not smaller than that of `CBOE-PUT` held.
- On the days when the rule sells no put, its mean return is at or below that of `CBOE-PUT`.

## The test

`uv run python scripts/backtest.py put-write-or-half-stocks`, on 2026-12-26 UTC. It ran on daily bars from 2008-01-03 to 2026-12-24 (4,775 periods, 228 months), with each ticker's spread, the monthly roll cost and UK tax. It is the sixth trial of its family. I then ran the five earlier members again, so that each record counts six trials. No verdict changed.

**The correction.** I ran the spec twice, and I had seen the first result before the second run. The thesis says that the rule always holds one of the two positions. My first spec let each ticker read the conditions at its own bar. Cboe's bars carry an earlier hour than `SPY`'s, so the two sometimes read a different day's VIX. In five months the rule held neither, and in three it held both. Now only `SPY`'s bar decides. No parameter changed. The correction made the result worse:

| | First run | Now |
| --- | --- | --- |
| Sharpe ratio | +0.67 | +0.62 |
| Return a year | +8.2% | +7.7% |
| Max drawdown | 25.6% | 27.5% |
| Deflated Sharpe ratio | 0.791 | 0.751 |
| Verdict | rejected | rejected |

The position differs on 202 days. The harness counts the six units of the family, and not my first run.

## The result

**Verdict: `rejected`, though none of the three refutations came true.** The deflated Sharpe ratio is 0.751 over 6 trials, against the level of 0.95. One other check of the verdict fails. After costs and tax, the rule's monthly Sharpe ratio over bills is 0.018 below the benchmark's (one-sided p = 0.67).

Three checks pass. StepM rejects a zero alpha at a family-wise error of 10%. The drawdown is under the cap. The rule qualifies for the shared pool: the same positions at random times do worse in 97% of the draws (p = 0.027).

These figures are net of costs and before UK tax:

| 2008 to 2026 | The rule | `CBOE-PUT` held |
| --- | --- | --- |
| Total | +308.4% | +249.9% |
| Return a year | +7.7% | +6.8% |
| Volatility | 11.7% | 14.0% |
| Sharpe ratio | +0.62 | +0.52 |
| Max drawdown | −27.5% | −37.2% |

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of `CBOE-PUT` | Yes, +0.62 against +0.52 |
| Smaller maximum drawdown | Yes, 27.5% against 37.2% |
| Higher mean return than `CBOE-PUT` on the days with no put sold | Yes, by 2.5 points a year, with a standard error of 5.2 |

**Did the thesis hold?** Its direction did, but the evidence is weak. The figures from here on are my own computations from the record's daily returns, net of costs and before UK tax. The Sharpe ratios are over bills, with no adjustment for autocorrelation. The intervals come from a circular block bootstrap in blocks of 63 days, with 4,000 draws.

| State | Days | The rule over bills, a year | `CBOE-PUT` over bills, a year | The rule's volatility | `CBOE-PUT`'s volatility |
| --- | --- | --- | --- | --- | --- |
| Put sold | 3,692 | +6.1% | +6.1% | 11.0% | 11.0% |
| Half in stocks | 1,083 | +8.6% | +6.1% | 14.0% | 21.2% |

- **The gain is in risk, as I expected.** With either condition false, half in stocks had two thirds of the put's volatility. The gap in return has a 95% interval from −5.7 to +11.4 points a year.
- **The Sharpe gap is not separated from zero.** It is 0.13 on this basis (+0.57 against +0.44), with an interval from −0.06 to +0.26.
- **Monthly returns do not show it.** After tax and by month, the rule trails. Daily returns over bills have a negative autocorrelation (−0.10), and the month is the fairer unit for a rule that trades each month.
- **Three crash months carry the gain.** The sum of the daily gaps is +10.0 points in 19 years. October 2008 gave +8.7, March 2020 +8.4 and November 2008 +6.2. The other 225 months sum to about −13 points.
- **Half in stocks was better than bills.** I also computed the parent's exit, bills in place of `SPY`, from the same daily returns. It leaves out the cost of the switches into bills. Its Sharpe ratio is +0.49 and its drawdown is 18.4%. So the stocks added return and also most of the extra drawdown.
- **A constant smaller put-write is not as good.** 84% in `CBOE-PUT` with bills has the rule's volatility, a Sharpe ratio of +0.44 and a drawdown of 31.8%.

**By span:**

| Span | Days with the put sold | The rule | `CBOE-PUT` | Drawdown, the rule | Drawdown, `CBOE-PUT` |
| --- | --- | --- | --- | --- | --- |
| 2008 and 2009 | 66% | +0.14 | +0.02 | 27.5% | 37.2% |
| 2010 to 2014 | 81% | +0.96 | +0.76 | 13.1% | 14.7% |
| 2015 to 2019 | 75% | +0.55 | +0.56 | 15.9% | 15.6% |
| From 2020 | 79% | +0.62 | +0.47 | 19.0% | 28.9% |

**The rebounds went the other way.** The thesis hoped that half in stocks would share the recoveries. The rule's worst months against `CBOE-PUT` were March 2009 (−5.3 points), October 2011 (−3.2), February 2008 (−3.2), November 2011 (−3.1) and November 2020 (−2.6). The premium of a put is large after a crash, and its seller did better in several of these months. That is the first point in the case against the rule.

**What the revision fixed, and what it did not.** The position now earns a return: +7.7% a year against the parent's +0.9%. Most of that is the return on stocks, with a market beta of 0.53. The alpha after the Fama–French five factors and momentum is +0.5% a year (standard error 1.0%). Costs take 3% of the Sharpe ratio before costs, against 35% for the parent.

**Why the deflated Sharpe ratio fails.** It counts the family's six trials and the spread of their Sharpe ratios. That spread is wide, because four of them hold a condor that earned about what bills did, and two hold stocks. Alone, the rule would look better. The family's count is the honest one, because I chose this position after its earlier members failed.

**After the source.** All the periods are after Carr and Wu's sample. The harness's split gives +0.76 against the benchmark's +0.65, with a mean excess of +0.002% a period. The split does not subtract bills. The check passes, but the paper tests neither condition.

**What I expected and what came.** I expected the put to be sold in 70% to 80% of months, a Sharpe ratio from 0 to 0.10 above `CBOE-PUT`'s, and a drawdown a few points smaller. The rule sold it on 77% of days, the gap was 0.10, and the drawdown was 10 points smaller. The write-ups that I had read come from the same years, so this agreement is weak evidence.

## What it did without

- **The curve before December 2007.** FRED's `VXVCLS` starts then, and so the test has two large crashes. The spec lists `cboe-vxv-pre-2007` under `wanted`.
- **The day of the roll.** The index sells its put on the third Friday, and the rule reads the conditions at the start of the month. So it often enters a put that is about two weeks old.
- **The delta of each day.** The 50% is the delta at the sale of an at-the-money put, and not the delta on the day of the switch.
- **Spreads in a crash.** The registry charges one mean roll cost for all years.

## Literature issues opened

None. The three sources have their reviews in `docs/literature/`, and I read no new source: this was an unattended run.
