# The Australian dollar while markets are calm

Draw `draw-1202125039`: an explore draw for a daily strategy in the fx market. This thesis was written before any test. Its test waits for the FX cost model (#1189), so that its costs are measured right.

## In brief

- **Claim:** Hold AUDUSD only while markets are calm, and it beats holding AUDUSD, as the Australian dollar falls when risk rises.
- **Rule:** Each day, hold AUDUSD long while the VIX's 20-day mean is below its 1-year median, else bills.
- **Result:** Sharpe -0.15 against AUDUSD's +0.08 from 2006 to 2026, with a drawdown of 40% against 39%; rejected.

## The claim

The Australian dollar is a risk-on currency: it rises with global growth and commodity prices, and falls when risk and volatility jump, as carry trades funded against it unwind. So hold AUDUSD long while the VIX's 20-day average is below its 1-year median, and bills otherwise. It earns AUDUSD's return and its carry in calm markets, steps aside in stress, and so has a higher Sharpe ratio than holding AUDUSD throughout.

## The mechanism

High-rate, commodity-linked currencies such as the Australian dollar are the ones carry traders hold. They lose in crises, when global FX volatility jumps and the trade unwinds (Menkhoff, Sarno, Schmeling and Schrimpf 2012). The yen is the other side of the same trade, and `yen-calm-filter-smoothed` held the dollar against the yen on the same signal. That rule cut its costs to a quarter of its Sharpe ratio, but still trailed USDJPY held. The Australian dollar earns positive carry against the dollar in most years, so being out in stress costs it less. The ones who lose are carry holders who stay in through the unwinds.

## The sources

- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/carry-fx-volatility.md`: carry losses come when global FX volatility rises.
- Ranaldo and Söderlind (2010), #1082, on safe-haven and risk currencies.
- `yen-calm-filter-smoothed` (#1330), the same signal on USDJPY.

## The exact rule

- Ticker: AUDUSD, with its quoted spread and its two short rates (#1081).
- Horizon: daily.
- Signal: hold while `mean(series(fred.VIXCLS), smooth) < median(series(fred.VIXCLS), window)`, with `smooth: 20` and `window: 252` daily VIX values.
- Sizing: the whole book long AUDUSD while the signal holds, else bills.
- Benchmark: the default, AUDUSD bought and held.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above AUDUSD's, with a much smaller drawdown, since it is out of the market in 2008 and 2020.

Refuted if the net Sharpe ratio is at or below AUDUSD's, or the deflated Sharpe ratio is below the harness's level.

## The result

Rejected. Run on 2006-05-16 to 2026-12-02, 5,344 daily periods, with IBKR's FX commission (#1189) and each pair's carry (#1081).

| Metric | Strategy, net | AUDUSD bought and held |
| --- | --- | --- |
| A year | -0.2% | +2.6% |
| Volatility | 7.2% | 9.5% |
| Sharpe ratio | +0.01 | +0.32 |
| Max drawdown | -43.9% | -33.0% |

- The deflated Sharpe ratio is 0.53, against the level of 0.95. StepM does not reject it, and its mean excess over AUDUSD held is negative.
- Its costs are 24% of capital over the 20 years, and 92% of its Sharpe ratio before costs. The minimum commission of $2 sets the cost of each small daily rebalance. But the rule fails before costs too: with costs at 92% of a net Sharpe ratio of 0.01, its Sharpe ratio before costs is below 0.2, still under AUDUSD's 0.32.
- The claim was that the filter steps aside in stress. It did not save much: in 2008 it lost 5% against AUDUSD's 13%, and in 2020 it lost 1% when AUDUSD gained 6%.
- Its worst drawdown, -43.9% from March 2012 to October 2023, is deeper than AUDUSD's own. The Australian dollar fell from 2012 to 2015 and again in 2021 in calm markets, when the VIX was below its median and the rule held it. It also trailed AUDUSD by the most in years with a stress spell, 2010 (+1% against +15%), 2016 and 2020, when it was out of the market. The years were measured; why it missed those gains was not.

Refuted: the net Sharpe ratio is far below AUDUSD's, and the drawdown is larger, not smaller. As with `yen-calm-filter-smoothed`, a low VIX did not mark the times the risk currency gained. Its large moves come from rates and commodity prices, which the VIX does not measure.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.46% | +0.43% |
| Sharpe ratio, net | -0.146 | -0.151 |
| Maximum drawdown | -39.3% | -39.6% |
| Costs, of capital | 6.9% | 7.6% |
| Deflated Sharpe ratio | 0.077 | 0.076 |

The verdict does not change.
