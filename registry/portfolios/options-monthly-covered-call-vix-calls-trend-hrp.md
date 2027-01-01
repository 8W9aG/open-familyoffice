# A covered call sized by its variance, VIX calls on a flat curve, and trend, under hierarchical risk parity

Draw `draw-0101125201`: an explore draw for a monthly portfolio in the options market. This thesis is committed before any test.

The draw suggested four strategies and `hrp` weighting. I use the weighting and two of the strategies: `vix-calls-when-curve-flat` and `time-series-momentum-long-capped-risk-sixth`. I leave out the other two:

- `pltr-gld-btc-triad` holds a stock that was picked after its rise. Its gold and Bitcoin are in the trend rule already.
- `vnq-sell-on-stress-and-downtrend` is rejected. It is weekly, and US property falls with stocks.

I add `covered-call-variance-managed`, a monthly rule that sells options. No portfolio holds any of the three members yet.

## In brief

- **Claim:** A rule that sells options, a rule that buys them and a trend rule have together a higher Sharpe ratio than each alone.
- **Rule:** Each month, hold the three rules at hierarchical risk parity weights from their last 252 daily returns.
- **Result:** Sharpe +0.64 against buy and hold's +0.53 from 1986 to 2026, with a drawdown of 15% against 76%; candidate.

## The claim

From the first day that all three members trade, the portfolio has a higher net Sharpe ratio over bills than each of its three members alone.

## The mechanism

Each member is paid for a different thing, and each loses in a different kind of market:

- **The seller of options** is `covered-call-variance-managed`. It holds the S&P 500 with a one-month 30-delta call sold against it (`CBOE-BXMD`), and holds less of it after a month of high variance. It is paid for stock risk and for short volatility. It loses in a crash that starts from a calm market, because it cuts only at the next month.
- **The buyer of options** is `vix-calls-when-curve-flat`. It holds the S&P 500 all the time, and adds VIX calls while the VIX curve is flat (`CBOE-VXTH` in place of `SPY`). It is paid for stock risk. Its calls pay in a fast crash and do nothing in a slow fall.
- **The trend rule** is `time-series-momentum-long-capped-risk-sixth`. It holds each of `SPY`, `TLT`, `GLD`, `USO`, `EURUSD` and `BTC-USD` that has risen over a year, at no more than a sixth each. It is paid for the slow reaction of prices to news. It loses when trends turn fast, and it leaves an asset that falls slowly.
- **Who loses.** Nobody new. The members' write-ups say who pays each premium. The portfolio claims only that the three risks are not the same one.

**Why hierarchical risk parity.** The first two members are both mostly the S&P 500. Inverse volatility would give that one risk two shares. HRP reads the correlation, so it should put the two in one cluster and give the trend rule the other half of the risk.

**The weak points:**

- Two of the three members are long US stocks nearly all the time, and the trend rule holds `SPY` too after a good year. So the three can fall together.
- The trend rule has the lowest volatility. HRP can give it most of the capital, and the portfolio is then mostly one member that is rejected.
- HRP doesn't read returns. It can't know that a member earns less than the others.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: HRP has a lower variance out of sample than minimum variance or inverse variance. The evidence is a simulation of 10 assets.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N is hard to beat out of sample. So the write-up compares HRP with a third each.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the source of the trend rule.
- Moreira and Muir (2017), reviewed in `docs/literature/volatility-managed-portfolios.md`: the source of the covered call's scale.

These are sources of the method or of one member. None tests this combination, so there is no source date to split the backtest at.

**Hindsight.** This is not a blind test. I read the results of the three members before I chose the third one. In their records, the covered call has a Sharpe ratio of +0.62 and a drawdown of 17% from 1986, the VIX-call rule +0.75 and 33% from 2009, and the trend rule +0.64 and 19% from 1994. The trend rule is rejected, after 35 trials in its family. I know that it had a Sharpe ratio of +0.94 after 2009 before bills are taken off. I know that it gained 1.4% in 2022, and that it lost 10.9% in 2018 and 2.8% in the spring of 2020. So the spec sets `chosen_by_results`. I have not computed any return or correlation of the mix.

## What the dependency graph says

The reports on `TLT`, `GLD`, `USO`, `EURUSD` and `BTC-USD` in `docs/tickers/` say that the latest build has no usable edge into any of them. `SPY`, `CBOE-BXMD` and `CBOE-VXTH` have no report. The suggested edges of the build as of 2020-01-01 are an empty list. The portfolio uses no edge.

## The exact rule

- **Members:** `covered-call-variance-managed`, `vix-calls-when-curve-flat` and `time-series-momentum-long-capped-risk-sixth`, all monthly, each with the parameters of its registered spec.
- **Weighting:** `hrp`, with `window: 252`, the window that the other option portfolios use. No other window is run.
- **Buffer:** none. All members trade once a month, so there is little turnover to save.
- **Costs and defaults:** the harness's defaults for venue, tax and bills. Orders are netted across members before costs.

## The result expected, and what refutes it

The members start in different years: the covered call in 1986, the trend rule in 1994 and the VIX-call rule in 2009. So I judge the claim on the **shared span**: from the first day that the VIX-call rule is in the market, on the members' returns in the same run. All Sharpe ratios are over bills.

I expect these five things on the shared span:

1. The portfolio's Sharpe ratio is 0.00 to 0.15 above that of the best member.
2. Its maximum drawdown is smaller than that of the covered call and that of the VIX-call rule.
3. Its return a year is below that of the VIX-call rule.
4. The mean weight of the trend rule is above a half.
5. Its Sharpe ratio is within 0.10 of that of the three members at a third each.

The claim is refuted if the portfolio's Sharpe ratio is not above that of each member. The rule will not change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --only options-monthly-covered-call-vix-calls-trend-hrp`, once, so the ledger counts 1 trial. The data runs from 1986-06-23 to 2026-12-31 (11,870 daily periods, with weekends from the start of Bitcoin's bars). The benchmark is the tickers bought and held, each from its first bar. The record is `backtests/portfolios/options-monthly-covered-call-vix-calls-trend-hrp.json`.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial. It tests the return against bills. Two checks keep the portfolio from "paper trade":

- **Excess after costs and tax:** the monthly Sharpe ratio over bills is 0.016 below the benchmark's (one-sided p 0.69).
- **Member selection:** the members were chosen with their results known, and no period ends after the choice on 2027-01-01.

**Did the thesis hold? Yes by its own test, but the margin is too small to count as evidence.** On the shared span, from 2009-01-02 (6,140 periods), the Sharpe ratio is above that of each member. The gap to the best member, the trend rule, is 0.017.

All rows are net of costs, before UK tax, and come from the same record:

| From 2009-01-02 | Total | A year | Volatility | Sharpe over bills | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The portfolio** | **+217%** | **+6.6%** | **6.5%** | **+0.80** | **−8.6%** |
| The covered call alone | +239% | +7.0% | 9.5% | +0.61 | −15.7% |
| The VIX-call rule alone | +764% | +12.7% | 16.0% | +0.74 | −33.4% |
| The trend rule alone | +264% | +7.4% | 7.7% | +0.78 | −11.5% |
| The members at a third each | +398% | +9.3% | 8.9% | +0.88 | −16.3% |
| The benchmark | +3,318% | +21.7% | 42.9% | +0.64 | −75.9% |
| Bills (`DTB3`) | +30% | +1.5% | | | 0.0% |

The row of a third each resets each day and pays no extra cost for that. No choice was made from it. Most of the benchmark's return and its drawdown come from Bitcoin.

The five expectations all came true:

| Expected | Result |
| --- | --- |
| Sharpe ratio 0.00 to 0.15 above the best member's | Yes, 0.02 above |
| Drawdown smaller than the covered call's and the VIX-call rule's | Yes, 8.6% against 15.7% and 33.4% |
| Return a year below the VIX-call rule's | Yes, +6.6% against +12.7% |
| Mean weight of the trend rule above a half | Yes, 63% |
| Sharpe ratio within 0.10 of a third each | Yes, 0.08 below |

**No gap in the Sharpe ratio can be told from zero.** Each 95% interval comes from a circular block bootstrap, with 4,000 draws in blocks of 63 periods:

| The portfolio's Sharpe ratio less that of | Gap | 95% interval |
| --- | ---: | --- |
| The covered call alone | +0.19 | −0.16 to +0.54 |
| The VIX-call rule alone | +0.06 | −0.40 to +0.52 |
| The trend rule alone | +0.02 | −0.21 to +0.24 |
| The members at a third each | −0.08 | −0.38 to +0.20 |
| The benchmark | +0.16 | −0.26 to +0.57 |

The sign of the gap to the trend rule is fragile too. It is +0.04 in monthly returns. Without 2020-02-20 to 2020-03-31 it is −0.002.

**HRP gave the covered call more capital when it held less.** This is the main thing that the test shows, and the thesis did not foresee it. The covered call cuts its own size after a month of high variance. HRP fits its weights to each member's book as it stands now, so a small book looks quiet, and a quiet member gets more capital. The table groups the 215 monthly decisions by the covered call's own exposure:

| The covered call's exposure | Months | Mean weight, covered call | VIX-call rule | Trend rule |
| --- | ---: | ---: | ---: | ---: |
| Below 0.25 | 27 | 76% | 2% | 21% |
| 0.25 to 0.5 | 34 | 40% | 5% | 55% |
| 0.5 to 0.97 | 50 | 23% | 9% | 68% |
| Above 0.97 | 104 | 15% | 10% | 75% |

The correlation of that weight with that exposure is −0.75. At the start of April 2020, HRP gave 99.8% of the capital to a covered call that held 1% of itself. So almost the whole portfolio was in bills for April. In effect, the covered call's brake became a brake on the whole portfolio. That is part of why the drawdown is small, and it costs return: the mean gross exposure over the full record is 52%.

**The VIX calls were hardly held when they paid.** From 2020-02-20 to 2020-03-23 the VIX-call rule gained 27.6%. Its weight was 19% in February and 5% in March, so the portfolio lost 6.7%. A third each gained 0.4%. HRP reads only variance, so it gives the option buyer little, whatever its calls do in a crash. Its mean weight on the shared span is 8%.

**In six falls of stocks,** the total return. I chose these spans after the test, from falls that are well known:

| Span | The portfolio | Covered call | VIX-call rule | Trend rule | A third each |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2011-07-22 to 2011-10-03 | −3.4% | −9.2% | −10.0% | −4.8% | −7.8% |
| 2018-01-29 to 2018-02-08 | −8.1% | −8.5% | −10.1% | −6.1% | −8.2% |
| 2018-10-01 to 2018-12-24 | −7.5% | −9.5% | −17.8% | −9.0% | −12.1% |
| 2020-02-20 to 2020-03-23 | −6.7% | −15.7% | +27.6% | −7.7% | +0.4% |
| 2022-01-03 to 2022-10-12 | −5.7% | −11.9% | −30.7% | +0.7% | −14.6% |
| 2025-02-19 to 2025-04-08 | −6.9% | −8.2% | −9.7% | −5.5% | −7.8% |

The portfolio lost in each one. As the thesis feared, the three can fall together: in the fast fall of early 2018, all of them lost 6% to 10% in two weeks.

**By span,** the Sharpe ratio over bills:

| | 2009 to 2015 | 2016 to 2019 | From 2020 |
| --- | ---: | ---: | ---: |
| **The portfolio** | **+0.36** | **+1.35** | **+0.85** |
| The covered call alone | +0.59 | +0.85 | +0.51 |
| The VIX-call rule alone | +0.64 | +0.75 | +0.84 |
| The trend rule alone | +0.17 | +1.16 | +0.99 |
| A third each | +0.64 | +1.11 | +1.01 |

The portfolio beat all three members only from 2016 to 2019. Until 2015 it was below both option rules.

**The correlations.** On the shared span the covered call and the VIX-call rule correlate at 0.65, as two holdings of the S&P 500 should. The trend rule correlates at 0.35 with the first and 0.26 with the second.

**Before the VIX-call rule.** From 1994-02-02 to 2008 only the covered call and the trend rule trade. There the portfolio's Sharpe ratio over bills is +0.36, below the covered call's +0.48 and the trend rule's +0.39. This span is not part of the claim, and it speaks against the weighting.

**What could come next.** One change comes from this result, and it would be a new trial in this line. It was not run: fixed equal weights, which can't reward a member for cutting its own size. The row of a third each already shows about what it would give, so it would not be a blind test. The same effect can appear in any portfolio that weighs by variance and holds a member that scales itself by variance.

## What it had to do without

- **A bear market of the 2008 kind.** FRED's three-month VIX index starts in December 2007, and the VIX-call rule needs a year of it. So the shared span misses 2008, which is when a trend rule and VIX calls should help most. `vix-calls-when-curve-flat` lists the option quotes that it wants under `wanted`.
- **Historical option spreads.** The roll costs of `CBOE-BXMD` and `CBOE-VXTH` come from the registry's estimates, not from quotes at each roll.
- **A regulated venue for the euro.** `EURUSD` is Yahoo's interbank quote.

The portfolio adds no `wanted` entry of its own. This was an unattended run, so no new source was read. Each source has its review in `docs/literature/`, so this draw opens no literature issue.
