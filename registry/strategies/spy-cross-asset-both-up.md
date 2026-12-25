# Stocks only while stocks and Treasuries have both risen over the year

Draw `draw-1225171222`: a revise draw for a quarterly strategy in equities, on `tlt-cross-asset-momentum`. This is a new trial in that unit's family, its sixth. This thesis was written before any test.

## In brief

- **Claim:** A year of rising Treasuries is good news for stocks, so hold stocks only after both have risen.
- **Rule:** Each quarter, hold SPY while its 252-day return is positive and the 10-year yield is below its level a year before, else bills.
- **Result:** Sharpe +0.33 against SPY's +0.54 from 1994 to 2026, with a drawdown of 34% against 55%; rejected.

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

## The result

The harness says **rejected**. Run on 1994-04-05 to 2026-12-24, 8,237 daily periods, as the sixth trial in the family of `tlt-cross-asset-momentum`. Returns, Sharpe ratios and drawdowns are net of costs and before UK tax. Bills earned 2.6% a year.

| Metric | Strategy, net | SPY bought and held |
| --- | --- | --- |
| A year | +5.2% | +10.6% |
| Volatility | 10.8% | 18.8% |
| Sharpe ratio | +0.33 | +0.54 |
| Max drawdown | -33.8% | -55.4% |

Three deciding checks failed:

- **Deflated Sharpe ratio:** 0.737 over 6 trials, against the level of 0.95.
- **StepM:** it does not reject zero alpha at a family-wise error of 10%.
- **Excess after costs and tax:** its monthly Sharpe ratio over bills is 0.12 below the benchmark's. Its mean excess over SPY is -0.030% a day.

The look-ahead oracle, maximum drawdown and position checks passed. Costs took 1% of the Sharpe ratio.

- **It was in SPY 35% of the time,** not the half that was expected. It made 17 separate trades.
- **It did not choose better days than chance.** The exposure null puts it at the 43rd percentile of random holdings with the same exposure (p = 0.57). The alpha on five factors and momentum is -1.4% a year, with a standard error of 1.6%.
- **It missed two bear markets.** It lost 4% from March 2000 to October 2002, and 4% from October 2007 to March 2009. SPY lost 48% and 55%. It was in bills for all of 2022. In 2001, 2002 and 2022 the stocks' own signal or the bond signal was enough to leave.
- **It took all of the crash of 2020.** Stocks and Treasuries had both risen over 2019, so it held SPY and lost 33.8% from 19 February to 23 March. Then it was in bills from April to July 2020, and missed much of the rebound. It made -7% in 2020, against +18% for SPY.
- **It missed strong years with rising yields.** It was in bills for all of 2017 and 2023 and most of 2021. It made +2%, +5% and +8%, against +21%, +26% and +29% for SPY.

### What stocks earned after each state

A scratch script put each of the 131 quarters in one of four states, by the signals at its start. The states with rising stocks come from the harness's own holdings. The other two come from the same data, read by the script. The figures are SPY's return over bills in the quarter that followed, before costs. The error is one standard error.

| Stocks over the year | Treasuries over the year | Quarters | SPY over bills, a quarter |
| --- | --- | --- | --- |
| rose | rose (held) | 46 | +2.5% ± 1.0% |
| rose | fell | 54 | +2.0% ± 0.9% |
| fell | rose | 21 | +1.9% ± 2.6% |
| fell | fell | 10 | +4.2% ± 1.6% |

- **The bond signal added almost nothing.** After stocks rose, a rise in Treasuries was worth +0.5% ± 1.4% a quarter. Over all quarters, it was worth -0.0% ± 1.3%.
- **Every state paid more than bills.** So each quarter in bills cost money on average. The worst state for the paper's signals, both down, had the best mean, but on only 10 quarters.
- The gain from rising Treasuries had the expected sign to 2020 and the other sign from 2021, on 3 held quarters. None of these differences can be told from zero.

### After the source

After the paper's publication (2020-12-31), over 1,502 periods, the harness's split gives a Sharpe ratio of +0.85, against +0.86 for SPY held. That looks like a draw, but the split's ratios do not subtract the bill return, and bills paid well in these years. Over bills, the ratio is +0.17 against +0.63. The rule made 4.2% a year, against 13.4%. So the edge did not hold after the source, and there was none before it: +0.31 against +0.47 over bills.

### Whether the thesis held

**The thesis is refuted**, by two of its three conditions:

- The Sharpe ratio is below SPY's: **refuted**.
- The deflated Sharpe ratio is below 0.95, and StepM does not reject zero alpha: **refuted**.
- SPY earned more after both rose than after only stocks rose: not refuted. But the gap is a third of its standard error, so it is no evidence for the bond signal.

The smaller drawdown did hold. It came from less time in stocks, not from better timing. The best of the family's six Sharpe ratios is this one, but that compares a stock rule with bond rules: SPY paid more than TLT.

The longer sample answers one question that the family left open. With 131 quarters from 1994, the paper's signal for stocks is still too small to see in one country at a quarterly step.

The family was run again, so each record counts 6 trials. Each earlier verdict stays rejected: `tlt-cross-asset-momentum` (DSR 0.079), `tlt-unless-both-cross-asset-signals-bearish` (0.167), `tlt-two-cross-asset-votes` (0.158), `tlt-cross-asset-exit-unless-steep` (0.393) and `tlt-cross-asset-reprieve-only-as-hedge` (0.167).

## What it had to do without

- **The paper's own construction.** Its full text was not read, so its lookback, its holding period and its positions are unknown. A quarterly step may be too slow for its signal.
- **Bond total returns.** The change in the yield leaves out the coupon. A total return over bills could change the state of a quarter in which yields moved little.
- **Other countries.** The paper has 20, and this unit has one. The returns of the others are under `wanted`.
- **A short side.** The rule holds bills where the paper's signals are against stocks.
- **An out-of-sample span.** The family's results and the known history of markets came before the rule.

## Literature issues

- Issue #4309 asks for a review of Pitkäjärvi, Suominen and Vaittinen (2020), the main source of the whole family. No issue asked for it before.
