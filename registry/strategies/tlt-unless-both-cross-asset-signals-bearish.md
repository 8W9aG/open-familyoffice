# Long Treasuries unless both cross-asset signals turn against them

Draw `draw-1215204548`: a revise draw for a quarterly strategy, on `tlt-cross-asset-momentum`. This is a new trial in that unit's family. This thesis was written before any test.

## What failed in the unit it revises

`tlt-cross-asset-momentum` held TLT only while TLT's 12-month return was above SPY's. Stocks beat long bonds in most years, so the rule was in TLT only 18% of the time, and in bills for the rest. From TLT's listing on, its net Sharpe ratio was 0.11, against 0.27 for TLT held, and the verdict is rejected (DSR 0.276). It did step out of the 2022 bond crash.

The comparison `TLT > SPY` asks the wrong question. The paper gives two separate signals: bonds' own past return predicts bonds with a positive sign, and stocks' past return predicts bonds with a negative sign. A comparison of the two returns ignores the sign of each. It leaves TLT after a year in which bonds rose 10% and stocks rose 20%, when the bond signal says to stay.

## The claim

Hold TLT, the 20+ year Treasury ETF, at all times except when both signals are bearish for bonds: TLT's own 12-month return is negative and SPY's 12-month return is positive. Then hold three-month bills. This keeps most of TLT's term premium, and it steps out only in the state that the two signals agree is the worst for bonds. The rule earns a higher Sharpe ratio than TLT held, with a smaller drawdown.

## The mechanism

Pitkäjärvi, Suominen and Vaittinen (2020) give slow-moving capital as the cause. A fall in bonds draws money out of them for months (time-series momentum). A rise in stocks lifts risk appetite and lowers the demand for safe assets, so money leaves bonds slowly. When both happen together, the two flows add, and bonds keep falling. The ones who lose are holders who rebalance into long bonds on a fixed calendar in that state, such as balanced funds that buy bonds after stocks have risen.

## The sources

- Pitkäjärvi, Suominen and Vaittinen (2020), "Cross-asset signals and time series momentum", Journal of Financial Economics 136(1), 63–85. As the unit it revises records, the abstract says that "past equity market returns are negative predictors of future bond market returns", and the full text was not read. The paper's sample end was not read, so none is given. The split for the after-source check is at its publication, 2020.
- `tlt-cross-asset-momentum`: the unit this revises.
- `docs/literature/time-series-momentum.md` (Moskowitz, Ooi and Pedersen 2012): the 12-month sign of an asset's own return predicts its next month's return, for bond futures among others.

## What the dependency graph says

There is no research report for TLT (`docs/tickers/TLT.md` does not exist), and the suggested edges from the 2020-01-01 build name no edge into TLT. The rule rests on the paper, not on a graph edge, so it names no `edges`.

## The exact rule

- Ticker traded: TLT. Signal ticker: SPY, read with `ticker()`, listed in `tickers` only so that the rule can read it. A when-clause true only on TLT keeps SPY out of the book (#1411), as in the unit it revises.
- Horizon: quarterly, on daily bars.
- Signal: hold TLT while `return(price, lookback) > 0 or return(ticker(SPY), lookback) <= 0`, with `lookback: 252` daily bars. The same lookback as the unit it revises, so the one change is the form of the rule.
- Sizing: the whole book long TLT while the signal holds, else bills.
- Benchmark: TLT bought and held.

## The result expected, and what refutes it

Expected: in TLT most of the time (about 70–80%). Out for most of 2022 (TLT's 2021 return was negative and SPY's was strongly positive), and out in other spells of rising yields with rising stocks after TLT's listing in 2002, such as 2013–2014 and 2017–2018. A net Sharpe ratio above TLT's, with a smaller drawdown.

Refuted if the net Sharpe ratio is at or below TLT held's, or the deflated Sharpe ratio, counted over the family, is below the harness's level.
