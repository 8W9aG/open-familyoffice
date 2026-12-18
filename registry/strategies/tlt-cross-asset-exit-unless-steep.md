# Long Treasuries unless both cross-asset signals turn against them on a flat curve

Draw `draw-1218004722`: a revise draw for a quarterly bonds strategy, on `tlt-unless-both-cross-asset-signals-bearish`. This is a new trial in the family of `tlt-cross-asset-momentum`, its fourth. This thesis was written before any test.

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
