# Sell the S&P 500 iron condor only while the variance premium is above its normal level

Draw `draw-1224103425`: a revise draw for `cboe-cndr-variance-premium`, a quarterly strategy in the options market. This thesis is committed before any test. It is the third trial of its family.

## In brief

- **Claim:** Selling the S&P 500 iron condor pays best while the variance premium is above its own normal level.
- **Rule:** Each quarter, hold the copied iron condor while the VIX less realised volatility is above its five-year median, else bills.
- **Result:** Sharpe +0.02 against CBOE-CNDR's +0.08 from 1998 to 2026, with a drawdown of 24% against 24%; rejected.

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

## The test

`uv run python scripts/backtest.py iron-condor-premium-above-normal --family`, on 2026-12-24. It ran on daily bars from 1998-04-02 to 2026-12-23 (7,224 periods, 345 months), with costs and the monthly roll cost. It ran the rule once, and no parameter changed after the thesis. It is the third trial of its family, so the two other members ran again too.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.456 over 3 trials, below the level of 0.95. These checks fail too:

- StepM does not reject a zero alpha at a family-wise error of 10%.
- The excess over the benchmark after costs and tax fails. The rule's monthly Sharpe ratio over bills is 0.026 below that of `CBOE-CNDR` held (one-sided p = 0.71).

The table is net of costs and before UK tax. The first two columns are from the record. The last two are my own sums from the committed records, on the same days.

| 1998 to 2026 | The rule | CBOE-CNDR held | The parent | Bills |
| --- | --- | --- | --- | --- |
| Total | +84.0% | +100.4% | +115.6% | +85.7% |
| Return a year | +2.1% | +2.5% | +2.7% | +2.2% |
| Volatility | 5.1% | 7.6% | 6.9% | 0.2% |
| Sharpe ratio | +0.02 | +0.08 | +0.11 | |
| Max drawdown | −23.5% | −24.5% | −18.5% | 0.0% |

- **Exposure:** it held the condor 45% of the time, in 26 spells.
- **Bills beat it.** It took 5.1% of volatility a year and ended below bills.
- **Factors:** the beta to the market is 0.06, and 0.10 when the market falls. The alpha after the Fama–French five factors and momentum is −0.6% a year (standard error 0.9%).
- **Shared pool:** it doesn't qualify.

**Did the thesis hold?** No. Three of its four refutations came true, and the fourth escaped by one point of drawdown.

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above the condor's | No, +0.02 against +0.08. The 95% interval of the gap is −0.33 to +0.23 |
| Drawdown smaller than the condor's | Yes, 23.5% against 24.5% |
| The condor returned more over bills on the days held than on the days out | No, +0.4% a year against +0.7%. The 95% interval of the gap is −5.6 to +4.7 points |
| Above the 84.4th percentile of random holdings | No, the 39.6th |

The intervals come from a circular block bootstrap with blocks of 21 days and 2,000 draws. They are wide. So the test shows no gain from the size of the premium, and it can't rule out a modest one.

**The premium's sign did more than its size.** I split the condor's days by the premium at the start of the quarter. I did this after the test, and it chose nothing in the rule.

| Premium at the quarter's start | Share of days | The condor over bills, a year |
| --- | --- | --- |
| Above its median: the rule holds | 45% | +0.4% |
| Above zero, but not above its median | 38% | +1.7% |
| At or below zero | 17% | −1.4% |

So the revision gave up the best group of the three. By quarter, the means of the three groups are +0.2%, +0.4% and −0.5%, with standard errors of 0.5% to 0.9%. None is separated from zero or from the others.

**The losses came after wide premiums.** The rule held the condor in four of its five worst quarters. The condor lost to bills by 10.4% in the second quarter of 2010, by 9.4% in the first of 2020, by 8.6% in the fourth of 2018 and by 7.2% in the fourth of 2014. A wide premium in points did not protect the seller from the next shock. The rule's drawdown ran from September 2014 to March 2020.

**The years.** These are Sharpe ratios over bills.

| Span | The rule | CBOE-CNDR held | The parent |
| --- | --- | --- | --- |
| April 1998 to 2007 | +0.56 | +0.50 | +0.58 |
| 2008 to 2014 | −0.10 | −0.15 | −0.31 |
| 2015 to 2026 | −0.22 | −0.14 | +0.02 |

- **After the source.** The harness's check passes after 2007-12-31, with a Sharpe ratio of +0.09 against the condor's +0.05. Those two figures don't subtract bills. Over bills, both are below zero in each span after 2007, so the pass is worth nothing.
- **After the launch.** Cboe launched the index in 2015. Since then the rule lost to bills, and by more than the condor did. All of its gain is in the years that Cboe back-tested.

**Why it failed.** The likely reasons, which this test doesn't separate:

- **The condor itself has paid nothing over bills since 2008.** A switch on a position with no pay can't add much, whichever line it uses.
- **The source predicts stock returns.** The condor has little stock exposure, and a sharp rise costs its seller as a sharp fall does. So a forecast of higher stock returns is not a forecast of a better condor.
- **One reading serves three condors.** The premium at the start of the quarter says little about the second and third ones.

**What comes next.** Three trials on this ticker have now failed, with two lines and two horizons. A fourth line on the same condor would mostly be a search for luck. The next revision should change the position, not the filter.

## What it had to do without

- **Costs before 2008.** The roll's cost is a mean of quotes from 2008 to 2026. Spreads were probably wider before, so the good years are probably too good.
- **Intraday realised volatility.** The source uses five-minute returns, and this rule uses daily closes.
- **Live index values before 2015.**

The parent's spec lists the paid option quotes and intraday data that would fill these gaps, so this spec lists none again.

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue. This was an unattended run, and it read no new source.

**Note, 2026-12-24 (`draw-1224193255`): the family now has four trials.** `iron-condor-dear-in-contango` adds a VIX term-structure contango gate (`VIXCLS < VXVCLS`) to the monthly variance-premium rule, and names this family. It beat `iron-condor-when-options-dear` over 2008 to 2026 but trailed bills, and was rejected. The rerun gives this unit a deflated Sharpe ratio of 0.382 over 4 trials, against 0.456 over 3 trials. Its returns and its verdict, rejected, did not change.

**Note, 2026-12-25 (`draw-1225053916`): the family now has five trials.** `option-side-variance-premium` holds a covered call while options are dear and a protective put while they are cheap, in place of the condor and bills, and names this family. It was rejected. The rerun gives this unit a deflated Sharpe ratio of 0.172 over 5 trials, against 0.382 over 4 trials. Its verdict, rejected, did not change.
