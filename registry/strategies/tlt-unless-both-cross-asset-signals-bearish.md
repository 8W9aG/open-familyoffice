# Long Treasuries unless both cross-asset signals turn against them

Draw `draw-1215204548`: a revise draw for a quarterly strategy, on `tlt-cross-asset-momentum`. This is a new trial in that unit's family. This thesis was written before any test.

## In brief

- **Claim:** Treasuries keep falling after a year in which they fell and stocks rose, so leave them only then.
- **Rule:** Each quarter, hold TLT unless its 252-day return is negative and SPY's is positive, else bills.
- **Result:** Sharpe -0.03 against TLT's +0.12 from 2002 to 2026, with a drawdown of 35% against 49%; rejected.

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

## The result

The harness says **rejected**. Run on 2002-10-02 to 2026-12-14, 6,089 daily periods, as the second trial in the family of `tlt-cross-asset-momentum`.

| Metric | Strategy, net | TLT bought and held |
| --- | --- | --- |
| A year | +0.8% | +2.6% |
| Volatility | 11.4% | 14.2% |
| Sharpe ratio | -0.03 | +0.13 |
| Max drawdown | -35.2% | -48.9% |

- The deflated Sharpe ratio is 0.377 over 2 trials, against the level of 0.95. StepM does not reject zero alpha. Its excess over TLT after costs and tax is negative. These are the failed gating checks.
- It is in TLT 57% of the time, against 25% for the unit it revises, so the first fix worked: it holds bonds more. But its days in TLT earned nothing: the in-market return is -0.002% a day, and the exposure null puts it at the 12th percentile of random holdings with the same exposure (p = 0.88). The days it was out are the days TLT rose.
- The two signals left TLT at the wrong times. It was out in the first half of 2010 and in the third quarter of 2011, when TLT rallied: TLT made +8% in 2010 and +33% in 2011, against -6% and 0% for the rule. TLT had fallen over the year before and stocks had risen, but bonds then rallied on the euro crisis and the US downgrade. It was out from July 2013 to July 2014, and made +14% in 2014 against TLT's +27%.
- **2022, the one event since publication, went against it.** It was out in the first half of 2022, as expected. In July 2022 SPY's 12-month return turned negative, so the stock signal no longer agreed, and the rule went back into TLT, which fell another 10% before July 2023. Its 2022 return was -13%, against -31% for TLT, while the unit it revises made +2%.
- **After the paper's publication** (2020-12-31), over 1,494 periods, its Sharpe ratio is -0.36, against -0.48 for TLT held and +0.40 for the unit it revises. Before it, its Sharpe ratio is 0.25 against TLT's 0.52.
- Costs are 0.3% of capital.

Refuted. Its net Sharpe ratio is below TLT held's, and the DSR is far below the level. Reading each signal by its sign does not rescue the cross-asset claim on TLT at a quarterly step: a negative year for bonds while stocks rose was as often followed by a bond rally as by more falls. The rerun of `tlt-cross-asset-momentum` for the family's two trials keeps its verdict, rejected (DSR 0.220).

## What it had to do without

- The paper's own construction: its full text was not read, so its lookback, its sample end and its sizing are unknown. The 252-day lookback and the sign rule are my construction.
- Data before TLT's listing in 2002: the 1994 bond rout, the case that best fits the claim, is not in the sample. A long Treasury total-return series from before 2002 would test it there.
- A volatility-scaled position, as in time-series momentum: the rule is all in or all out.

## Literature issues

None opened. The paper is already named in the unit this revises, and the run is unattended, so no new source was read. `docs/literature/time-series-momentum.md` covers Moskowitz, Ooi and Pedersen (2012).
