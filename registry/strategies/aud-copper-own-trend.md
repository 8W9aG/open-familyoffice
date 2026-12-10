# The Australian dollar while copper and the dollar itself both rise

Draw `draw-1210095817`: a revise draw for a daily strategy in the fx market, of `aud-copper-trend`. This thesis was written before any test.

## The claim

Hold AUDUSD long only while copper's price and AUDUSD's own price both rose over the last 63 daily bars, and bills otherwise. This rule has a higher Sharpe ratio than AUDUSD bought and held.

## What failed in `aud-copper-trend`

`aud-copper-trend` held AUDUSD while copper's 63-day return was above zero. It was rejected: Sharpe ratio -0.16 against AUDUSD's +0.08, with a drawdown of 52% against 39%. Its write-up found two faults:

1. **The signal came late.** The rule helped in 2008 and 2009, but trailed AUDUSD in 11 of the 16 years from 2011 to 2026. The likely reason is that the Australian dollar moves before copper does (Chen, Rogoff and Rossi 2010), so copper's past trend still says "hold" after the currency has turned.
2. **Costs took 89% of its Sharpe ratio before costs.** The signal switched often around a 63-day return of zero.

This revision keeps copper's trend and adds the currency's own 63-day trend as a second condition. When the Australian dollar turns down first, as Chen, Rogoff and Rossi found, the second condition takes the book out at once and does not wait for copper. The rule holds AUDUSD on fewer days, so it should switch less often than the copper rule alone, though not certainly: a switch now happens when either condition changes. The rest stays: one pair, long or bills, a daily check, the same 63-day window.

## The mechanism

Metals are a large part of Australia's exports. When their prices rise, Australia's terms of trade improve and the Australian dollar rises (Chen and Rogoff 2003). Commodity futures and currencies both trend (Moskowitz, Ooi and Pedersen 2012). The currency carries news of commodity demand before the commodity price does (Chen, Rogoff and Rossi 2010). So the currency's own trend tells when the move has ended, and copper's trend tells whether the move has a cause in the terms of trade. Holding only when both agree keeps the trend that has both a cause and momentum. The ones who lose are holders of the Australian dollar who stay in after it turns down, and trend followers who sell on a currency move with no move in copper behind it.

## The sources

- Chen and Rogoff (2003), "Commodity currencies", Journal of International Economics 60(1). It finds a contemporaneous link of commodity prices and the exchange rate. Its sample ends before the backtest starts in 2006. It has literature issue #2059.
- Chen, Rogoff and Rossi (2010), "Can exchange rates forecast commodity prices?", Quarterly Journal of Economics 125(3). It finds that commodity currencies forecast commodity prices. Its sample ends before the backtest starts in 2006. It has literature issue #1587.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: futures and currencies trend.
- `aud-copper-trend`, the unit that this revises, and `aud-calm-filter`, the family's first trial.

The rule is not any paper's rule, so the spec gives no `source`.

## What the dependency graph says

There is no research report on AUDUSD in `docs/tickers/`, and the graph's edges are on the Modal Volume, not in this checkout. The thesis uses no edge from the graph.

## The exact rule

- Ticker: AUDUSD, with its quoted spread and its two short rates (#1081).
- Condition 1: copper's front-month close (`yahoo-finance` `HG=F`, read as a series, not held) rose over the last `lookback: 63` daily bars.
- Condition 2: AUDUSD's own price rose over the last `lookback: 63` daily bars.
- Sizing: the whole book long AUDUSD while both conditions hold, else bills.
- The window is 63 bars, as in `aud-copper-trend` and `commodity-currencies-lead-commodities`. It is not tuned here.
- Benchmark: the default, AUDUSD bought and held.
- Family: `aud-calm-filter`. This is the family's third trial.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above AUDUSD's, with a smaller drawdown than both AUDUSD and `aud-copper-trend`, and a smaller share of the Sharpe ratio taken by costs than 89%.

Refuted if the net Sharpe ratio is at or below AUDUSD's, or the deflated Sharpe ratio over the family's three trials is below the harness's level.
