# The Australian dollar while copper rises

Draw `draw-1205000659`: a revise draw for a daily strategy in the fx market, of `aud-calm-filter`. This thesis was written before any test.

## The claim

The Australian dollar follows the prices of the metals that Australia exports. Commodity prices trend. So hold AUDUSD long while copper's price rose over the last 63 daily bars, and bills while it fell. This rule has a higher Sharpe ratio than AUDUSD bought and held.

## What failed in `aud-calm-filter`

`aud-calm-filter` held AUDUSD while the VIX was low. It was rejected: Sharpe ratio +0.01 net against AUDUSD's +0.32. The rule held AUDUSD from 2012 to 2015 and in 2021, when the VIX was low but the Australian dollar fell. Its write-up said that the large moves of the Australian dollar come from rates and commodity prices, which the VIX does not measure. This revision replaces the VIX with a commodity price. It keeps the rest: one pair, long or bills, a daily check.

## The mechanism

Metals and energy are most of Australia's exports. When their prices rise, Australia's terms of trade improve, more dollars flow in to buy its exports, and the Australian dollar rises. Chen and Rogoff (2003) found that world commodity prices in US dollars explain much of the real exchange rate of the Australian and New Zealand dollars. Commodity futures prices also trend: time-series momentum earns money in commodities (Moskowitz, Ooi and Pedersen 2012). If copper's trend persists, and the Australian dollar follows copper, copper's past trend tells when to hold the Australian dollar. The ones who lose are holders of the Australian dollar who stay in when metal prices fall, such as in 2008, 2011 to 2015 and 2022.

Copper is a proxy. Iron ore is Australia's largest export, and no registered dataset prices it. Copper is the base metal with the longest daily series here (COMEX front month, `HG=F` on Yahoo), and it moves with industrial demand from China, as iron ore does.

## The sources

- Chen and Rogoff (2003), "Commodity currencies", Journal of International Economics 60(1), doi:10.1016/S0022-1996(02)00072-7. It finds a contemporaneous link of commodity prices and the exchange rate, not a forecast. The trend is this test's addition. Its sample is quarterly data that ends before the backtest starts in 2006, so all of the backtest is after it. The spec gives no `source`, because the rule is not the paper's.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: commodity futures trend.
- Chen, Rogoff and Rossi (2010), #1587, found the opposite direction: commodity currencies forecast commodity prices. `commodity-currencies-lead-commodities` tested that direction and was rejected. If the currency leads, copper's trend may come too late to help.
- `aud-calm-filter`, the unit that this revises.

## The exact rule

- Ticker: AUDUSD, with its quoted spread and its two short rates (#1081).
- Signal: copper's front-month close (`yahoo-finance` `HG=F`, read as a series, not held) rose over the last `lookback: 63` daily bars, which is about one quarter. 63 bars is the window of `commodity-currencies-lead-commodities`, chosen so that it is not tuned here.
- Sizing: the whole book long AUDUSD while the signal holds, else bills.
- Benchmark: the default, AUDUSD bought and held.
- Family: `aud-calm-filter`. This is the family's second trial.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above AUDUSD's, with a smaller drawdown, since copper fell in 2008, from 2011 to 2015 and in 2022.

Refuted if the net Sharpe ratio is at or below AUDUSD's, or the deflated Sharpe ratio is below the harness's level.
