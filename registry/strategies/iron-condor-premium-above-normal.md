# Sell the S&P 500 iron condor only while the variance premium is above its normal level

Draw `draw-1224103425`: a revise draw for `cboe-cndr-variance-premium`, a quarterly strategy in the options market. This thesis is committed before any test. It is the third trial of its family.

## The claim

At the start of each quarter, take the premium: the VIX less the volatility that `SPY` realised over the last 21 trading days. Hold `CBOE-CNDR` (the copied Cboe S&P 500 Iron Condor Index) while the premium is above its own median over the last five years. Hold three-month Treasury bills otherwise. After costs, this earns a higher Sharpe ratio than `CBOE-CNDR` bought and held, and than the parent rule, with a smaller maximum drawdown.

## What failed in the parent, and what this changes

The parent holds the condor while the premium is above zero. The harness rejected it, with a Sharpe ratio of +0.23 against +0.19 for the condor held. Its sibling `iron-condor-when-options-dear` read the same line each month, and was rejected too.

- **The line at zero hardly decides anything.** The VIX is above realised volatility most of the time, so the parent held the condor for 85% of its days. A rule that is nearly always in earns nearly what the condor earns. It landed at the 84th percentile of random holdings with the same exposure.
- **The condor's average pay is small.** Its return over bills is about 1% a year after costs. So a seller who sells at any premium above zero sells often for too little.

This revision keeps the ticker, the quarter, the two inputs and the benchmark. It changes the line only, from zero to the premium's normal level. That should cut the time in the market to about half, and keep the half that pays best.

## The mechanism

Buyers of index options pay for insurance, and the seller earns the gap between the volatility priced in and the volatility that follows. The seller's costs do not depend on that gap. The registry charges 4.9 basis points for each monthly roll, and the bought wings cost their own premium. So when the gap is thin, the costs and the wings take most of it. When the gap is wide, more is left for the seller.

The size of the gap carries information, and not only its sign. Bollerslev, Tauchen and Zhou (2009) fit a line through it, so a larger premium predicts a larger return over the next quarter. Their fitted return is still negative at a premium of zero. Who loses: hedgers who must buy protection when it is dear, because their risk limits bind after a scare.

The median of five years is the normal level because the usual premium drifts with the regime. A fixed number of points would need fitting.

The case against it is strong:

- The premium in points is widest after a jump in the VIX. The rule then sells just after a scare, and a second fall in the same quarter hits the condor in full.
- The signal is read once a quarter, and the condor rolls each month. So the second and third condors of a quarter are sold at a premium that the rule has not checked.
- The source's result is on stocks. The condor has little stock exposure, so the forecast may not carry over to it.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11). Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It is the main source. Its sample ends on 2007-12-31, and it was published in 2009. Its Section 4.2.2 measures the premium as a difference of volatilities, as this rule does, with a t-statistic of 2.75 at one quarter. It uses five-minute returns, and its fit is weaker with daily ones.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. *Review of Financial Studies* 22(3). Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500 from 1996 to 2003.

Neither tests an iron condor, or a line at the median.

**Hindsight.** I read the write-ups of the parent and the sibling before I wrote this. So I know that the condor earned most of its return before 2008 and little after it, and that the line at zero cut the drawdown from 24.5% to 18.5%. I have computed no return of `CBOE-CNDR` by the size of the premium. Cboe launched the index in 2015, so its earlier values are a back-test that Cboe chose to publish.

## What the dependency graph says

`CBOE-CNDR` has no report in `docs/tickers/`. The current graph and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. So the thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Ticker: `CBOE-CNDR`. Benchmark: `CBOE-CNDR` bought and held, as for the parent. `SPY` is read and never held.
- Rebalance: quarterly, on daily bars.
- Premium: FRED's `VIXCLS`, as known then, less the standard deviation of `SPY`'s last 21 daily changes in the VIX's units.
- Condition: the premium is above its median over the last 1,260 bars. When it is true, all in `CBOE-CNDR`. When it is false, all in bills.
- Parameters: `window: 21` bars, the parent's. `unit: 0.00062994` is 1 / (100 × √252), which the rule divides by because the grammar has no product. `normal: 1260` bars is five years, long enough to hold calm and turbulent spells. None is tuned, and this draw will try no other value.
- The median needs five years of `SPY`, so the test starts in 1998 and not in 1993.

## The result expected, and what refutes it

Expected: the rule holds the condor for 40% to 60% of the days, with a volatility well below the condor's. The return a year may be below the condor's, because the rule is in bills half the time. So the check on the mean excess over the benchmark may fail, even if the thesis holds.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-CNDR` held on the same days.
- The maximum drawdown is not smaller than that of `CBOE-CNDR` held.
- `CBOE-CNDR` returned no more over bills, on average, on the days that the rule held it than on the days that it did not. This is the direct test of whether the size of the premium matters.
- The rule lands at or below the 84.4th percentile of random holdings with the same exposure, where the parent landed.
