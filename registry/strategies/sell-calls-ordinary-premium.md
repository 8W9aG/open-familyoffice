# Sell calls on the S&P 500 only while the variance premium is ordinary

Draw `draw-1227130431`: a revise draw for `iron-condor-premium-above-normal`, a quarterly strategy in the options market. This thesis is committed before any test. It is the seventh trial of the family of `cboe-cndr-variance-premium`.

## In brief

- **Claim:** Selling calls on stocks pays while options are moderately dear, and costs too much after a scare.
- **Rule:** Each quarter, hold `CBOE-BXMD` while the VIX less realised volatility is between zero and its five-year median, else `SPY`.
- **Result:** Sharpe +0.45 against SPY's +0.44 from 1998 to 2026, with a drawdown of 54% against 55%; rejected.

## The claim

At the start of each quarter, take the premium: the VIX less the volatility that `SPY` realised over the last 21 trading days. While the premium is above zero but not above its own five-year median, hold `CBOE-BXMD`: the S&P 500 with a one-month 30-delta call sold each month. Otherwise hold `SPY` with no call sold. After costs, this earns a higher Sharpe ratio than `SPY` held, and than `CBOE-BXMD` held.

## What failed in the drawn unit, and what this changes

The drawn unit holds `CBOE-CNDR`, an iron condor, while the premium is above its median, and bills otherwise. The harness rejected it, with a Sharpe ratio of +0.02 against +0.08 for the condor held. Its write-up gives three reasons:

- **The position paid nothing.** The condor has earned nothing over bills since 2008, so no filter could add much. The write-up says to change the position next, not the filter.
- **The source predicts stock returns, and the condor holds almost no stocks.**
- **The rule sold options in the wrong state.** The condor earned +0.4% a year over bills after a wide premium, −1.4% after a premium at or below zero, and +1.7% in the ordinary state between them.

This revision changes the position. It always holds the S&P 500, so it earns the return that the source predicts. The premium decides only whether a call is sold against the stocks. It also sells in the ordinary state, and not in the wide one.

No unit in the registry tests this rule. `covered-call-otm-when-options-dear` holds the same two tickers, but it sells the call at every premium above zero. The two rules differ only while the premium is above its median.

## The mechanism

A covered call gives up the stock's rise above the strike in return for the call's price. Whether that pays depends on two things: how dear the call is, and how far stocks rise next.

- **Premium at or below zero.** The call is priced below the volatility that stocks now have. The seller is paid too little for the risk, so the rule sells nothing.
- **Ordinary premium.** The call is priced above realised volatility, and the forecast of stock returns is modest. The seller keeps the gap, and the cap costs little.
- **Wide premium.** The call is dearest here, but the premium is usually wide after a scare. Bollerslev, Tauchen and Zhou (2009) find that stocks return most over the next quarter in this state. So the cap binds in the rebound, and it costs more than the call's price brings in.

Who loses: the buyers of calls in the ordinary state, who pay more than the volatility that follows. In the wide state, the losers are the hedgers who sell stocks or pay for protection after a scare.

The case against it is strong:

- Options are dearest when the premium is wide, so a seller gives up the best price. `covered-call-otm-when-options-dear` sells there, and beat `SPY`.
- The source's forecast is weaker with daily returns than with the five-minute returns that it uses.
- A 30-delta call costs little, so the two holdings move nearly together. Any gap will be hard to separate from luck.
- The premium is read once a quarter, and the call rolls each month.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11). Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It is the main source. Its sample ends on 2007-12-31, and it was published on 2009-02-12. Its Section 4.2.2 measures the premium as a difference of volatilities, as this rule does, with a t-statistic of 2.75 at one quarter.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. *Review of Financial Studies* 22(3). Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500 from 1996 to 2003.

Neither tests a covered call, or a line at the median.

**Hindsight.** The choice of the ordinary state comes from the split in the drawn unit's write-up, which was made after its test on the same years. So this is a trial fitted in part to 1998 to 2026, and the source's date does not remove that. I also know from the family's write-ups that `CBOE-BXMD` had a Sharpe ratio near that of `SPY` over the full span. I have computed no return of `CBOE-BXMD` or `SPY` by the size of the premium.

## What the dependency graph says

No `CBOE-` ticker and no `SPY` has a report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 are empty. So the thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-BXMD` and `SPY`. Benchmark: `SPY` bought and held.
- Rebalance: quarterly, on daily bars, always 100% in one of the two.
- Premium: FRED's `VIXCLS`, as known then, less the standard deviation of `SPY`'s last 21 daily changes in the VIX's units.
- Condition: the premium is above zero, and at or below its median over the last 1,260 bars. When it is true, all in `CBOE-BXMD`. When it is false, all in `SPY`.
- Only `SPY`'s own bars decide. Cboe's bars start some hours earlier, and could read another day's VIX.
- Parameters: `window: 21`, `unit: 0.00062994` (1 / (100 × √252)) and `normal: 1260`, all from the drawn unit. None is tuned, and this draw will try no other value.
- The median needs five years of `SPY`, so the test starts in 1998.

## The result expected, and what refutes it

Expected: the rule holds `CBOE-BXMD` for 30% to 45% of the days. Its Sharpe ratio is 0.02 to 0.08 above that of `SPY`, with a drawdown close to that of `SPY`. A gap of that size will probably fail the check on the excess over the benchmark.

Refuted if any of these is true, after costs and on the same days:

- The Sharpe ratio is at or below that of `SPY` held.
- The Sharpe ratio is at or below that of `CBOE-BXMD` held.
- The mean of `CBOE-BXMD` less `SPY` is no higher in the quarters that the rule sells calls than in the quarters that it does not. This is the direct test of the claim.
- The mean of `CBOE-BXMD` less `SPY` is at or above zero in the quarters with a wide premium. Then the cap did not cost more than the call brought in.

## The test

`uv run python scripts/backtest.py sell-calls-ordinary-premium`, on 2026-12-27. It ran on daily bars from 1998-04-02 to 2026-12-24 (7,228 periods, 345 months), with the spreads and the monthly roll costs. It ran the rule once, and no parameter changed after the thesis. It is the seventh trial of its family.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.699 over 7 trials, below the level of 0.95. These checks fail too:

- StepM does not reject a zero alpha at a family-wise error of 10%.
- After costs and tax, the monthly Sharpe ratio over bills is 0.041 below that of `SPY` (one-sided p = 0.99).
- The maximum drawdown of 53.8% is over the cap of 50%.

The table is from the record. It is net of costs and before UK tax, and the dividends of `SPY` are net of the tax withheld at source.

| 1998 to 2026 | The rule | SPY held |
| --- | --- | --- |
| Total | +913.0% | +912.3% |
| Return a year | +8.4% | +8.4% |
| Volatility | 18.6% | 19.4% |
| Sharpe ratio | +0.45 | +0.44 |
| Max drawdown | −53.8% | −55.4% |

- **Exposure:** it was always in the market. It held `CBOE-BXMD` for 33% of the days, in 22 spells.
- **Factors:** the beta to the market is 0.93. The alpha after the Fama–French five factors and momentum is −0.6% a year (standard error 0.5%).
- **Random dates:** the rule lands at the 62nd percentile of random holdings with the same exposure (p = 0.39).
- **Shared pool:** it doesn't qualify.

**Did the thesis hold?** None of its four refutations came true, but no test separates the rule from luck. So the thesis is not shown.

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of `SPY` | Yes, +0.45 against +0.44. The 95% interval of the gap is −0.04 to +0.06 |
| Sharpe ratio above that of `CBOE-BXMD` | A tie, +0.411 against +0.409. The 95% interval of the gap is −0.08 to +0.08 |
| `CBOE-BXMD` less `SPY` is higher in the quarters with calls sold | Yes, −0.02% a quarter against −0.42%, with standard errors of 0.38 and 0.30 points |
| `CBOE-BXMD` less `SPY` is below zero after a wide premium | Yes, −0.38% a quarter, with a standard error of 0.35 points |

The first row's ratios are the harness's, which adjusts for autocorrelation. The other figures in this table, and the rest of this section, are my own sums from the record and the stored prices. They make no such adjustment. The `CBOE-BXMD` column charges 1.1 basis points a month for the roll. The intervals come from a circular block bootstrap with blocks of 21 days and 2,000 draws.

**Selling calls did not pay in any state.** I rebuilt the premium at the start of each quarter. This split agrees with the harness's holdings in 112 of 115 quarters. The other three, 2008 Q1, 2018 Q2 and 2022 Q1, were near a line.

| Premium at the quarter's start | Quarters | `CBOE-BXMD` less `SPY`, a quarter | Standard error |
| --- | --- | --- | --- |
| Above zero, at or below its median: calls sold | 41 | +0.11% | 0.36 |
| Above its median | 54 | −0.38% | 0.35 |
| At or below zero | 20 | −0.89% | 0.64 |

The order fits the thesis, but each figure is within 1.5 standard errors of zero. In the ordinary state, the call's price only paid for the cap. So the rule avoided a cost at best, and it earned no premium.

**A few rebounds set the split.** The cap cost most in 2020 Q2, when `SPY` rose 20.2% and `CBOE-BXMD` 10.5%. The rule held `SPY` then, because the premium was below zero. It sold calls into 2025 Q2, and gave up 7.4 points of that rebound.

**Part of the tie with `SPY` is the treatment of dividends.** The harness takes withholding tax from the dividends of `SPY`. The Cboe index is a total return, so its dividends bear no such tax. With gross dividends on both sides, the rule returns +8.8% a year against +8.7%, and the 95% interval of the gap in the Sharpe ratio is still −0.03 to +0.06.

**By span**, the Sharpe ratios over bills are:

| Span | The rule | SPY held | CBOE-BXMD held |
| --- | --- | --- | --- |
| April 1998 to 2007 | +0.16 | +0.13 | +0.29 |
| 2008 and 2009 | −0.19 | −0.18 | −0.04 |
| 2010 to 2019 | +0.91 | +0.87 | +0.75 |
| 2020 to 2026 | +0.57 | +0.61 | +0.48 |

**After the source.** The edge did not hold. After 2007-12-31, the harness's split gives a Sharpe ratio of +0.67 against +0.68 for `SPY`, with a mean excess of −0.002% a period. Before that date it was +0.38 against +0.33. The split does not subtract bills.

**What the revision fixed, and what it did not.** The position now earns a return: +8.4% a year against +2.1% for the drawn unit. That is the return on stocks, and `SPY` alone gives it. The choice of when to sell calls added nothing that this test can see.

**What I expected and what came.** The time in calls was in the expected range. The gain in the Sharpe ratio, 0.01, was below the expected 0.02 to 0.08.

**The family.** The six other members ran again with this seventh trial, at their own run times. Their deflated Sharpe ratios fell a little, and each stays rejected.

**What comes next.** Seven trials have now read this premium from the VIX and daily closes, on four positions. None passed. Another line or position on the same signal would mostly be a search for luck. A revision needs a better measure of the premium, such as realised variance from five-minute returns.

## What it had to do without

- **Costs before 2008.** The roll costs come from quotes of 2008 to 2026. Spreads were probably wider before, so the early years are probably too good for `CBOE-BXMD`. The `wanted` entry would measure them.
- **Realised variance from intraday returns.** The source uses five-minute returns, and this rule uses daily closes. The family's root unit lists that dataset under `wanted`.
- **Live index values for the early years.** Cboe back-tested the values from before the launch of the index.

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue. This was an unattended run, and it read no new source.
