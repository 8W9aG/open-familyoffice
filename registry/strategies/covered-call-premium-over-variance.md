# A covered call sized by the variance premium over variance

Draw `draw-1228061617`: a revise draw for `cboe-cndr-variance-premium`, a quarterly strategy in the options market. I commit this thesis before any test.

## In brief

- **Claim:** A covered call should be sized by how far implied variance is above realised variance, not held in full at any positive premium.
- **Rule:** Each quarter, hold `CBOE-BXMD` at (VIX² − RV²) / RV², from 0 to 1, with RV from SPY's last 21 daily returns, and bills for the rest.
- **Result:** Sharpe +0.55 against CBOE-BXMD's +0.57 from 1993 to 2026, with a drawdown of 33% against 47%; rejected.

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

## The test

`uv run python scripts/backtest.py covered-call-premium-over-variance --family`, on 2026-12-28. It ran on daily bars from 1993-04-02 to 2026-12-24 (8,487 periods, 405 months), with the spreads and the monthly roll costs. It is the eighth trial of its family. No parameter changed after the thesis, and no other rule was tried. The seven earlier members ran again, and each stays rejected.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.842 over 8 trials, below the level of 0.95. Two other checks fail:

- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and tax, the monthly Sharpe ratio over bills is 0.048 below that of `CBOE-BXMD` held (one-sided p = 0.84).

The table is from the record. It is net of costs and before UK tax.

| 1993 to 2026 | The rule | `CBOE-BXMD` held |
| --- | --- | --- |
| Total | +936.5% | +2,186.5% |
| Return a year | +7.2% | +9.7% |
| Volatility | 10.0% | 15.7% |
| Sharpe ratio | +0.55 | +0.57 |
| Max drawdown | −32.7% | −47.1% |
| Mean exposure | 59% | 100% |

- **Factors:** the alpha after the Fama–French five factors and momentum is 0.0% a year (standard error 1.3%).
- **Random dates:** the rule lands at the 58th percentile of random holdings with the same exposure (p = 0.42).
- **Shared pool:** it doesn't qualify.

**Did the thesis hold? No.** All four refutations came true:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of `CBOE-BXMD` | **No**, +0.55 against +0.57 |
| Smaller drawdown than a constant share with the same mean exposure | **No**, 32.7% against 29.3% |
| `CBOE-BXMD` earns more over bills in quarters that start with a full share | **No**, +1.7% a quarter against +2.1% in the others. The gap is −0.3 points, with a standard error of 1.1 |
| Sharpe ratio above that of `CBOE-BXMD` after 2007 | **No**, +0.45 against +0.47 over bills |

The first row is the harness's, which adjusts for autocorrelation. The other rows, and the rest of this section, are my own sums from the record's daily returns, with no such adjustment. The constant share is reset each day and pays no cost for the resets. In a circular block bootstrap with blocks of 21 days and 2,000 draws, the 95% interval of the gap in Sharpe ratio is −0.25 to +0.23. After 2007 it is −0.31 to +0.36. So the data can't separate the rule from its benchmark in either direction.

**The premium did not order the returns.** The table groups the 135 quarters by the share just after the rebalance:

| Share | Quarters | `CBOE-BXMD` over bills, a quarter | Standard error | Mean volatility in the quarter |
| --- | --- | --- | --- | --- |
| Zero | 20 | +1.4% | 2.0% | 16.4% |
| Above 0, below 0.5 | 36 | +1.5% | 1.2% | 15.1% |
| 0.5 to 1 | 23 | +3.6% | 1.2% | 12.6% |
| Full | 56 | +1.7% | 0.8% | 11.7% |

The share did forecast the risk: volatility falls as the share rises. It did not forecast the pay. The correlation between the share and the quarter's return over bills is 0.05. The rule was only partly invested in 59 quarters and out in 20, and the covered call paid on average in each group.

**One large save and one large miss.**

| Quarter | Share at the start | `CBOE-BXMD` over bills | The rule's return |
| --- | --- | --- | --- |
| 2008 Q4 | 0.11 | −21.2% | −2.4% |
| 2020 Q1 | 1.00 | −21.2% | −20.9% |
| 2020 Q2 | 0.00 | +10.5% | −2.8% |
| 2001 Q3 | 1.00 | −14.9% | −14.8% |
| 2009 Q2 | 0.00 | +16.1% | 0.0% |

The rule took the fall of early 2020 in full and then held bills through the rebound. That is the case that the thesis made against it. The 2.8% loss in 2020 Q2 comes on the first day of the quarter, before the rebalance filled.

By span, the Sharpe ratio over bills, then the maximum drawdown:

| Span | The rule | `CBOE-BXMD` held |
| --- | --- | --- |
| To the end of 2007 | +0.57, −24.0% | +0.58, −39.7% |
| 2008 and 2009 | +0.43, −8.9% | −0.04, −45.9% |
| 2010 to 2019 | +0.58, −17.8% | +0.75, −17.7% |
| From 2020 | +0.33, −32.3% | +0.49, −32.3% |

The rule beat its benchmark only in 2008 and 2009.

**After the source.** The harness's split passes: over the 4,773 periods after 2007, the Sharpe ratio is +0.70 against +0.64. That split does not subtract the bills, and the rule holds many bills. Over the bills the order turns round, as the fourth row of the first table of tests shows. The mean excess over the benchmark is −0.012% a period.

**What this says about the family.** Eight trials now read the same premium at a quarterly or monthly rebalance, with a condor, a put, a covered call or stocks. A gate, a median and now a slope have all failed to add to holding the ticker. The premium from daily closes doesn't forecast the pay of option sellers well enough to size on it. Another size from the VIX and 21-day variance would add a trial and little evidence. A later revision needs a new input.

## What it had to do without

- **Intraday realised variance.** The paper uses five-minute returns. This rule uses 21 daily closes, and the noise enters both parts of the share (`cboe-spx-intraday-5m` under `wanted`).
- **A roll cost for each month.** `roll_bps` is one mean of 2008 to 2026, so it is too low in a crisis and before 2008.

## Literature

All three sources have their reviews in `docs/literature/`, so this draw opens no literature issue.
