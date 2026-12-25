# Long Treasuries unless both cross-asset signals turn against them on a flat curve

Draw `draw-1218004722`: a revise draw for a quarterly bonds strategy, on `tlt-unless-both-cross-asset-signals-bearish`. This is a new trial in the family of `tlt-cross-asset-momentum`, its fourth. This thesis was written before any test.

## In brief

- **Claim:** Leave Treasuries after a year of falling bonds and rising stocks, but only when the yield curve is flat.
- **Rule:** Each quarter, hold TLT unless its 252-day return is negative, SPY's is positive and T10Y3M is at or below its five-year mean, else bills.
- **Result:** Sharpe +0.11 against TLT's +0.12 from 2002 to 2026, with a drawdown of 44% against 49%; rejected.

## What failed in the unit it revises

`tlt-unless-both-cross-asset-signals-bearish` held TLT unless TLT's 252-day return was negative and SPY's was positive, and then held bills. It was rejected: a net Sharpe ratio of -0.03 against TLT's +0.13 from 2002 to 2026, and a DSR of 0.377. Its days out of TLT were the days that TLT rose. It was out in the first half of 2010, in the third quarter of 2011 and from July 2013 to July 2014, and TLT rallied in each of these spells. `tlt-two-cross-asset-votes`, which sized TLT by the same two votes, failed in the same spells.

In each of those spells, the two signals were bearish, but the yield curve was steep: the 10-year yield was well above the 3-month bill rate. A steep curve means that a long bond pays a large carry over bills, and Campbell and Shiller (1991) find that a high spread forecasts a fall in the long yield. So the bond's expected excess return was high when the rule left it. The cross-asset signals measure flows, and they ignore the price that a holder is paid to wait.

## The claim

Hold TLT at all times, except when three things hold together: TLT's own 12-month return is negative, SPY's 12-month return is positive, and the 10-year less 3-month Treasury spread is at or below its mean of the last five years. Then hold three-month bills. The rule leaves TLT only when the flows are against bonds and the carry does not pay for the risk. It earns a higher Sharpe ratio than TLT held, with a smaller drawdown.

## The mechanism

Pitkäjärvi, Suominen and Vaittinen (2020) give slow-moving capital as the cause of the two signals. A fall in bonds draws money out of them for months, and a rise in stocks draws money from safe assets to risky ones. When both happen, bonds tend to keep falling. But a steep curve makes long bonds cheap: their yield is high against bills, and buyers who reach for carry step in. That demand opposes the slow outflows, so the outflows forecast less. On a flat curve, nobody is paid to take the other side, and the outflows can push prices down further. The ones who lose are holders who keep long bonds on a flat curve while money leaves them, and who buy them on a fixed calendar.

## The sources

- Pitkäjärvi, Suominen and Vaittinen (2020), "Cross-asset signals and time series momentum", Journal of Financial Economics 136(1), 63–85. As the units of this family record, the abstract says that "past equity market returns are negative predictors of future bond market returns". The full text was not read, and the paper's sample end was not read, so none is given. The split for the after-source check is at its publication, 2020.
- Campbell and Shiller (1991), the yield-spread finding, as `bond-futures-term-spread` uses it: a high long-short spread forecasts a fall in the long yield. Its sample end was not read, so none is given. This unit uses the same spread (FRED `T10Y3M`) and the same five-year mean as that unit, not a tuned one.
- `docs/literature/time-series-momentum.md` (Moskowitz, Ooi and Pedersen 2012): the 12-month sign of an asset's own return predicts its next return, for bond futures among others.
- `docs/literature/bond-risk-premia.md`: the slope of the curve is a predictor of bond excess returns.

## What the dependency graph says

`docs/tickers/TLT.md` section 4 says that the latest build has no usable edge into TLT, so no series in the graph predicts it. The rule rests on the papers, not on a graph edge, so it names no `edges`. The report reads TLT's full history to 2026-12-16, but this rule does not come from it: it comes from the family's failures and from `bond-futures-term-spread`.

## The exact rule

- Ticker traded: TLT. Signal ticker: SPY, read with `ticker()`, listed in `tickers` only so that the rule can read it. A when-clause true only on TLT keeps SPY out of the book (#1411), as in the units this revises.
- Signal series: FRED `T10Y3M`, as known at each bar.
- Horizon: quarterly, on daily bars.
- Hold TLT while `return(price, 252) > 0`, or `return(ticker(SPY), 252) <= 0`, or `T10Y3M > mean(T10Y3M, 1260)`. Else hold bills. The lookback of 252 bars is the family's, and the window of 1,260 values is `bond-futures-term-spread`'s.
- Sizing: the whole book long TLT while the signal holds, else bills.
- Benchmark: TLT bought and held.

## The result expected, and what refutes it

Expected: in TLT more of the time than the unit it revises (more than 57%), because a steep curve now vetoes some exits. In TLT through the rallies of 2010, 2011 and 2014, if the curve was then steeper than its five-year mean. Out in the bearish states on a flat curve. A net Sharpe ratio above TLT's, with a smaller drawdown.

Refuted if the net Sharpe ratio is at or below TLT held's, or the deflated Sharpe ratio, counted over the family's four trials, is below the harness's level.

## The result

The harness says **rejected**. Run on 2002-10-02 to 2026-12-17, 6,092 daily periods, as the fourth trial in the family of `tlt-cross-asset-momentum`.

| Metric | Strategy, net | TLT bought and held |
| --- | --- | --- |
| A year | +2.4% | +2.5% |
| Volatility | 12.9% | 14.2% |
| Sharpe ratio | +0.11 | +0.13 |
| Max drawdown | -44.4% | -48.9% |

- The deflated Sharpe ratio is 0.520 over 4 trials, against the level of 0.95. StepM does not reject zero alpha. Its excess over TLT after costs and tax is negative. These are the failed gating checks.
- It is the best trial of the family so far: its Sharpe ratio of +0.11 is above -0.12, -0.03 and -0.04 for the other three. But it is still below TLT's, so the thesis is refuted.
- It is in TLT 76% of the time, against 57% for the unit it revises, as expected. Its days in TLT earned the same as TLT: the in-market excess is zero, and the exposure null puts it at the 49th percentile of random holdings with the same exposure (p = 0.51). So the rule did not choose better days than chance. Its smaller drawdown comes from fewer days in TLT, not from better ones.
- **The veto worked where the thesis said it would.** The steep curve kept the rule in TLT for all of 2010, 2011 and 2014, so it made +8.4%, +33.2% and +26.7%, the same as TLT. The unit it revises made -6%, 0% and +14% in those years. In 2013 it left only from July to October, and made -10.6% against TLT's -13.8%.
- **The veto also kept it in for all of 2022.** In the first half of 2022 the two flow signals were bearish, but the curve was still above its five-year mean, which held the flat curves of 2018 to 2020. So the rule held TLT and lost 31.5%, the same as TLT. The unit it revises was out for that half and lost 13%. This one year costs more than the three rallies gave.
- Its exits on a flat curve were mixed. It was out from April 2006 to April 2007 (-1.4% against 0.0%), in the last quarter of 2007 and in 2017 (+1.4% against +8.8%), all of which cost it. It was out from July 2023 to October 2024 and from April to October 2025, which helped: +6.6% against +2.2% in 2023, -6.9% against -8.6% in 2024 and +6.3% against +3.6% in 2025.
- **After the paper's publication** (2020-12-31), over 1,497 periods, its Sharpe ratio is -0.52, against -0.50 for TLT held. Before it, its Sharpe ratio is 0.49 against TLT's 0.52. So the edge did not hold after the source: the rule is about TLT on both sides of the split.
- The first year, from 2002-10-02 to 2003-10-01, is in bills, because the rule needs 252 bars of TLT. Costs are 0.2% of capital.

Refuted. Its net Sharpe ratio is below TLT held's, and the DSR is far below the level. A steep curve did mark the bearish states that were followed by rallies from 2010 to 2014. But a five-year mean is a slow standard, and in 2022 it let a curve that was steep only against the flat years before it veto the one exit that mattered most. The flow signals and the carry veto together come close to TLT bought and held, and no closer. The rerun of the family for its four trials keeps each earlier verdict: `tlt-cross-asset-momentum` is rejected (DSR 0.134), `tlt-unless-both-cross-asset-signals-bearish` is rejected (DSR 0.256), and `tlt-two-cross-asset-votes` is rejected (DSR 0.242).

## What it had to do without

- The paper's own construction: its full text was not read, so its lookback, its sample end and its sizing are unknown. The 252-day lookback and the sign rule are this family's construction.
- A carry measure in the paper's terms: T10Y3M is the 10-year less 3-month spread, not the 20-year yield that TLT holds, and its five-year mean is `bond-futures-term-spread`'s choice, not a tested one. A level of the spread, or a real yield, may mark cheap bonds better than a moving mean.
- Data before TLT's listing in 2002: the 1994 bond rout and the high-inflation years, when flat curves and falling bonds came together, are not in the sample.

## Literature issues

None opened. Pitkäjärvi, Suominen and Vaittinen (2020) is named in the units this revises. Campbell and Shiller (1991) has an open literature issue, #1332, and `docs/literature/bond-risk-premia.md` covers the slope of the curve as a predictor. The run is unattended, so no new source was read.
