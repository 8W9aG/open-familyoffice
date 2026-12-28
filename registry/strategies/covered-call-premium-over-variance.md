# A covered call sized by the variance premium over variance

Draw `draw-1228061617`: a revise draw for `cboe-cndr-variance-premium`, a quarterly strategy in the options market. I commit this thesis before any test.

## What failed in the units that this revises

`cboe-cndr-variance-premium` holds Cboe's iron condor while the VIX is above `SPY`'s realised volatility, else bills. It was rejected, and so were the six units that revised it. Their write-ups name three faults that this unit answers:

1. **The condor leaves out what the paper forecasts.** Bollerslev, Tauchen and Zhou (2009) forecast the return on stocks. A condor has almost no exposure to stocks, and it earned little over bills after 2007.
2. **The gate is on or off at zero.** It held the condor in 85% of days. A VIX just over realised volatility got the same position as a VIX at twice it. The paper's result is a slope: a larger premium goes with a larger return.
3. **The gate doesn't look at risk.** The premium can be positive while variance is high, as it was at the start of 2008 Q4.

`put-write-variance-ratio`, in another family, held `CBOE-PUT` at min(1, VIX² / RV²). Its write-up says that a fourth size from the same two inputs is unlikely to add evidence. That unit and its two relatives change the position only when the VIX is below realised volatility, or on variance alone. None of them changes it across the positive premiums, where most days lie. This unit does, and its sample adds 1993 to 2006. The warning still counts against it.

## The claim

At the start of each quarter, hold `CBOE-BXMD` (the S&P 500 with a one-month 30-delta call sold each month) at a share of (VIX² − RV²) / RV², at least 0 and at most 1. RV is `SPY`'s realised volatility over 21 trading days, in the VIX's units. Three-month Treasury bills hold the rest. This earns a higher net Sharpe ratio than `CBOE-BXMD` bought and held, with a smaller maximum drawdown.

## The mechanism

- **What the holder is paid for.** A covered call holds stocks and sells volatility (Israelov and Nielsen, 2015). The variance premium is the price that investors pay for insurance against variance. In the paper it also forecasts the return on stocks, so both parts should pay more when it is wide.
- **Why divide by variance.** An investor with constant risk aversion γ holds a share of expected excess return over γ times variance. The paper's quarterly slope is 0.47: each unit of premium, in monthly percentages squared, adds 0.47 points a year. The same unit of variance is 0.0012 a year. So the share is (0.0047 / 0.0012) / γ, or 3.9 / γ, times the premium over variance. With γ at 3.9, the share is the premium over variance itself. That is an ordinary value of γ, and it leaves no number to fit.
- **What it does.** The share is full when the VIX is at least 1.41 times realised volatility, where implied variance is twice realised variance. It is half at 1.22 times, and zero at 1 or below.
- **Who loses.** Investors who buy index options as insurance pay the premium. Holders who sell calls at a fixed size carry the risk in the quarters with little pay for it.

**The case against the rule.**

- Realised variance is in the bottom of the ratio, so the share is largest after calm months. Calm months come before some crashes, such as 2020 Q1.
- The share is low just after a crash, when stocks often rebound.
- The paper's intercept of −2.08 is dropped, because its t-statistic is −0.56. With daily returns in place of five-minute returns, the paper's own fit is weaker.
- `option-side-variance-premium` found that `CBOE-BXMD` returned a mean of 2.0% a quarter in the 20 quarters with no premium. The rule holds bills in those quarters.

## The sources

- **Bollerslev, T., Tauchen, G. and Zhou, H. (2009).** Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11), pp. 4463–4492. Reviewed in `docs/literature/expected-stock-returns-variance-risk-premia.md`. Its sample ends in December 2007, and it was published online on 2009-02-12. It tests the S&P 500's return, not a covered call or a sizing rule.
- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Reviewed in `docs/literature/covered-calls-uncovered.md`.
- **Moreira, A. and Muir, T. (2017).** Volatility-Managed Portfolios. *Journal of Finance* 72(4). Reviewed in `docs/literature/volatility-managed-portfolios.md`. It scales a position by the inverse of its last month's variance.

**Hindsight.** This is not a blind test. I read the results of all seven members of the family, and of other units that hold `CBOE-BXMD` or `CBOE-PUT`. The best known is `covered-call-variance-managed`, a `candidate` with a drawdown of 17%. I chose `CBOE-BXMD` knowing that it did better than the condor. I have not computed this rule's share or its return on any day.

## What the dependency graph says

`CBOE-BXMD` has no report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` names no `CBOE-` ticker. The thesis uses no edge.

## The exact rule

- **Ticker:** `CBOE-BXMD`. **Reads:** `SPY`, never traded, and FRED's `VIXCLS` as known at each bar.
- **Benchmark:** `CBOE-BXMD` bought and held.
- **Family:** `cboe-cndr-variance-premium`, trial 8.
- **Rebalance:** quarterly, on daily bars. The share drifts between the rebalances.
- **Share:** VIX² / (`annual_variance` × s²) − 1, at least 0 and at most 1, where s is the standard deviation of `SPY`'s last `window` daily returns. Bills hold the rest.
- **Parameters:** `window: 21`, as in the parent. `annual_variance: 2520000` is 100² × 252, which puts a daily variance in the units of VIX². I tune neither, and this draw tries no other value.

## The result expected, and what refutes it

Expected: a mean share of 0.6 to 0.8, and a lower return than `CBOE-BXMD` with a smaller volatility. The gap in Sharpe ratio is probably too small for the check on the excess over the benchmark. With 8 trials, the deflated Sharpe ratio may fail too.

Refuted if any of these is true, after costs and on the same days:

- The Sharpe ratio is at or below that of `CBOE-BXMD` held.
- The maximum drawdown is not smaller than that of a constant share of `CBOE-BXMD` with the same mean exposure.
- `CBOE-BXMD`'s mean return over bills is no higher in the quarters that start with a full share than in the other quarters. This is the direct test of the slope.
- After 2007, the Sharpe ratio is at or below that of `CBOE-BXMD` held.
