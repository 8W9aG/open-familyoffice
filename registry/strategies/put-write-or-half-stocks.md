# Sell the put only while it is dear and the VIX curve slopes up, else hold half in stocks

Draw `draw-1226183825`: a revise draw for `iron-condor-dear-in-contango`, a monthly strategy in the options market. I commit this thesis before any test. It is the sixth trial of the `cboe-cndr-variance-premium` family.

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
