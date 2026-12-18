# Futures trend, crypto and equity timing, monthly, under inverse volatility

Draw `draw-1218041615`: a revise draw for a monthly portfolio in the futures market. It drew `fx-daily-cross-asset-invvol`. This unit is a new trial in that family. A portfolio spec has no `family` field, so the description names the family, as `cross-asset-daily-invvol-earning-sleeves` does. The old unit and its result stay published. This thesis was written before any test of this unit.

## The claim

`fx-daily-cross-asset-invvol` failed in two ways. First, inverse volatility gave 41% of its weight to `commodity-hedging-pressure`, a long-short futures sleeve with low volatility and a negative Sharpe ratio. Second, the portfolio was daily, and its daily reweighting cost 62% of its Sharpe ratio before costs. Its diversification held: the sleeves' pairwise daily correlations were below 0.09.

This revision keeps the futures market and the inverse-volatility weighting, and changes two things. It replaces the commodity sleeve with a futures sleeve that has a known premium, trend following in futures, and it makes the portfolio monthly. So the claim is: a monthly inverse-volatility mix of `time-series-momentum-futures-long`, `crypto-vix-calm` and `equity-premium-timing` has a net Sharpe ratio above its best sleeve's.

## The mechanism

- With near-zero correlations, inverse volatility gives each sleeve about an equal share of risk. Then the mix's Sharpe ratio is about the sum of the sleeves' Sharpe ratios divided by the square root of their number. A sleeve with a negative Sharpe ratio pulls the mix down. That is what the commodity sleeve did in the parent.
- Trend following in futures earns from slow reaction to news and from hedgers who pay to lay off risk (Moskowitz, Ooi and Pedersen 2012). It tends to earn in long sell-offs, when the equity and crypto sleeves are in bills or losing. So its correlation with the two other sleeves should stay low.
- The two other sleeves are paid as the parent's write-up says: the equity sleeve by the equity premium when the term spread forecasts it, and the crypto sleeve by crypto's buyers in calm markets.
- A portfolio acts at its finest sleeve's horizon. All three sleeves are monthly or quarterly, so the portfolio reweights once a month, not each day. That should cut the cost of the reweighting, which was the parent's largest loss.

## The sources

- Maillard, Roncalli and Teïletche (2010), "The Properties of Equally Weighted Risk Contribution Portfolios", reviewed in `docs/literature/equal-risk-contribution.md`. With equal correlations, equal risk contribution is inverse volatility.
- Moskowitz, Ooi and Pedersen (2012), "Time Series Momentum", the source of `time-series-momentum-futures-long`. Its spec gives the sample end as 2009 and the publication as 2012.
- The other sleeves' own sources, as their write-ups give them.
- The parent unit's result in `registry/portfolios/fx-daily-cross-asset-invvol.md`. This revision is chosen after that result was known, and after the futures sleeve's own record was published (a Sharpe ratio of +0.50 over bills, rejected alone). So the choice carries hindsight. This trial counts in the family with the parent and with `cross-asset-daily-invvol-earning-sleeves`.

A portfolio spec has no `source` field, so the harness gives no split at a source's date.

## What the dependency graph says

The reports in `docs/tickers/` on NQ, ZB and ZC say that the latest build has no usable edge for them. No report covers ES, ZN, 6E, GC, HG, SPY, BTC-USD or ETH-USD. The portfolio rests on no edge of the dependency graph.

## The exact rule

- Sleeves:
  - `time-series-momentum-futures-long`: monthly. Long each of ES, NQ, ZN, ZB, 6E, GC, HG and ZC whose return over 252 weekdays is above 0, weighted by inverse 63-weekday volatility and capped at 25% each, bills otherwise. It replaces `commodity-hedging-pressure`.
  - `crypto-vix-calm`: monthly, unchanged. BTC-USD and ETH-USD in equal shares while the VIX is below its median of the last 252 days, bills otherwise.
  - `equity-premium-timing`: quarterly, unchanged. SPY when a term-spread regression forecasts the next quarter's return above bills, bills otherwise.
- Removed: `commodity-hedging-pressure`, which lost, and `yen-stress-trend-exit`, which is daily and would keep the portfolio daily. Its Sharpe ratio over bills was +0.13 from 1993 in the parent's record.
- Weighting: `inverse_volatility` over a trailing window of 252 daily closes, as in the parent. Orders are netted across sleeves before costs. No buffer.
- Benchmark: the portfolio harness's default.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the best sleeve's, with costs that take less than a third of the Sharpe ratio before costs.

Refuted if:

- the net Sharpe ratio is at or below the best sleeve's,
- or the deflated Sharpe ratio is below the harness's level,
- or costs take more than a third of the Sharpe ratio before costs.
