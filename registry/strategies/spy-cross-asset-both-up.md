# Stocks only while stocks and Treasuries have both risen over the year

Draw `draw-1225171222`: a revise draw for a quarterly strategy in equities, on `tlt-cross-asset-momentum`. This is a new trial in that unit's family, its sixth. This thesis was written before any test.

## What failed in the unit it revises

`tlt-cross-asset-momentum` held TLT while TLT's 12-month return was above SPY's. It was rejected: a net Sharpe ratio of -0.12 against TLT's +0.13 from 2002 to 2026. Four revisions followed, and all were rejected. Two causes recur in their write-ups:

- **All five trials trade the bond half of the paper.** Pitkäjärvi, Suominen and Vaittinen (2020) make two claims. Past stock returns predict bonds with a negative sign, and past bond returns predict stocks with a positive sign. The family tested only the first. In each trial, the days in TLT earned about nothing, or no more than TLT.
- **The sample is short.** TLT lists in 2002, so the rules had few signal changes. Each write-up asks for a bond series from before 2002.

This revision tests the second claim, on stocks. The bond is then only a signal, so a yield can stand in for it, and the test can start in the 1990s.

## The claim

Hold SPY only while both past returns are positive: SPY rose over the last 12 months, and Treasuries rose too, so the 10-year yield fell. Hold three-month bills otherwise. A year of rising bonds is good news for the next quarter of stocks, beyond the stocks' own trend. So the rule earns a higher Sharpe ratio than SPY held, with a smaller drawdown.

## The mechanism

The paper gives slow-moving capital as the cause. When bonds have risen, the funding conditions of banks and levered investors improve, and their money moves into stocks over months. When bonds have fallen, credit tightens, and the money for stocks shrinks slowly. The stocks' own 12-month return measures the flow that is already in them. The ones who lose are holders who buy stocks on a fixed calendar after a year of rising yields.

**The reason for doubt.** Stocks have paid a premium over bills in most years. So a rule that holds bills whenever yields rose gives up much of that premium. Since about 2000 yields have often risen with good growth news, as in 2013 and 2021, and stocks rose with them.

## The sources

- Pitkäjärvi, Suominen and Vaittinen (2020), "Cross-asset signals and time series momentum", *Journal of Financial Economics* 136(1), 63–85. This is the main source. Its abstract, as `tlt-cross-asset-momentum` records it: "past bond market returns are positive predictors of future equity market returns and past equity market returns are negative predictors of future bond market returns". The full text was not read, so no sample end is given. The backtest is split at its publication, 2020.
- `docs/literature/time-series-momentum.md` (Moskowitz, Ooi and Pedersen 2012): the 12-month sign of an asset's own return.
- The five earlier trials of the family, with results to December 2026. They gave the reason for this revision. I also know the broad history of stocks and yields, so the backtest is not out of sample.

## What the dependency graph says

SPY has no research report, and the suggested edges from the 2020-01-01 build are empty. The rule rests on the paper and uses no graph edge, so it names no `edges`.

## The exact rule

- **Ticker:** SPY. **Horizon:** quarterly, on daily bars.
- **Signal series:** FRED `DGS10`, the 10-year Treasury yield, as known at each bar.
- **Condition:** `return(price, 252) > 0` and `DGS10 < lag(DGS10, 252)`. The lookback of 252 is the family's.
- **Sizing:** the whole book in SPY while the condition holds, else bills. It is the paper's long state for stocks, as I understand it. The states where the signals disagree, or where both are negative, are bills here, because the rule is long only.
- **Benchmark:** SPY bought and held.

A fall in the yield is the sign of the bond's price return. It leaves out the coupon, so a year of slightly rising yields counts as a bad year for bonds.

## The result expected, and what refutes it

Expected: in SPY about half of the time. Out in 2022 and in the later parts of the falls of 2001 to 2002 and 2008, from the stocks' own signal. Also out for some strong years with rising yields, such as 2013 and 2021.

The thesis is refuted if one of these is true:

- The net Sharpe ratio is at or below that of SPY held.
- The deflated Sharpe ratio over the family's six trials is below the harness's level, or StepM does not reject zero alpha.
- SPY earns no more a day over bills in the quarters after both rose than in the quarters after SPY rose and Treasuries fell. The bond signal then adds nothing to the stocks' own trend.
