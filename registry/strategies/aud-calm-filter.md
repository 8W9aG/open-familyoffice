# The Australian dollar while markets are calm

Draw `draw-1202125039`: an explore draw for a daily strategy in the fx market. This thesis was written before any test. Its test waits for the FX cost model (#1189), so that its costs are measured right.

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
