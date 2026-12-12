# The yen carry rule, crypto and equity timing, daily, under inverse volatility, without the commodity sleeve

Draw `draw-1212231533`: a revise draw for a daily portfolio in the equities market. It drew `fx-daily-cross-asset-invvol`. This unit is a new trial in that family (`family: fx-daily-cross-asset-invvol`). The old unit and its result stay published. This thesis was written before any test of this unit.

## The claim

`fx-daily-cross-asset-invvol` was rejected because inverse volatility gave the largest weight (41%) to `commodity-hedging-pressure`, a long-short sleeve with low volatility and a negative Sharpe ratio (−0.36 from 1993). The sleeves' diversification held: their pairwise daily correlations were below 0.09. So with the losing sleeve removed, the same inverse-volatility rule on the three other sleeves gives a net Sharpe ratio above the best sleeve's.

## The mechanism

- With near-zero correlations, inverse volatility gives each sleeve about an equal share of risk. Then the mix's Sharpe ratio is about the sum of the sleeves' Sharpe ratios divided by the square root of their number. A sleeve with a negative Sharpe ratio and an equal share of risk lowers the mix. A sleeve with a positive Sharpe ratio raises the mix above the best sleeve only when its Sharpe ratio is large enough. With the old record's Sharpe ratios over bills from 1993, `crypto-vix-calm` +0.63, `equity-premium-timing` +0.42 and `yen-stress-trend-exit` +0.13, this arithmetic gives (0.63 + 0.42 + 0.13) / √3 ≈ 0.68, against the best sleeve's 0.63. The four-sleeve mix gave 0.41 by the same arithmetic.
- Each sleeve is paid by another group, as the old write-up says: the yen carry rule by those who fund in or hedge with the yen, the equity sleeve by the equity premium when the term spread forecasts it, and the crypto sleeve by crypto's buyers in calm markets.
- Removing the commodity sleeve also removes eight futures from the daily reweighting. So the cost of the reweighting should fall, because fewer small orders pay a minimum commission (#1640).

## The sources

- Maillard, Roncalli and Teïletche (2010), "The Properties of Equally Weighted Risk Contribution Portfolios", reviewed in `docs/literature/equal-risk-contribution.md`. With equal correlations, equal risk contribution is inverse volatility.
- The sleeves' own sources, as their write-ups give them.
- The parent unit's result in `registry/portfolios/fx-daily-cross-asset-invvol.md`. This revision is chosen after that result was known. The choice to remove the sleeve with the negative Sharpe ratio uses the whole sample, so it carries hindsight. The family's deflated Sharpe ratio counts this trial with the parent.

A portfolio spec has no `source` field, so the harness gives no split at a source's date.

## What the dependency graph says

No report in `docs/tickers/` covers SPY, BTC-USD, ETH-USD or USDJPY. The portfolio rests on no edge of the dependency graph. The sleeves' own rules use the VIX, the term spread and their own prices, as their write-ups say.

## The exact rule

- Sleeves, unchanged from the parent:
  - `yen-stress-trend-exit`: daily. USDJPY long while the VIX is calm and USDJPY is above its level of 252 trading days before, bills otherwise.
  - `crypto-vix-calm`: monthly. BTC-USD and ETH-USD in equal shares while the VIX is below its median of the last 252 days, bills otherwise.
  - `equity-premium-timing`: quarterly. SPY when a term-spread regression forecasts the next quarter's return above bills, bills otherwise.
- Removed: `commodity-hedging-pressure`. No sleeve replaces it. The yen rule keeps the portfolio daily, as drawn.
- Weighting: `inverse_volatility` over a trailing window of 252 daily returns, as in the parent. Orders are netted across sleeves before costs.
- Benchmark: the portfolio harness's default.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the best sleeve's Sharpe ratio over bills on the same span, and above the parent's +0.05. The cost share of the Sharpe ratio before costs falls below the parent's 62%.

Refuted if:

- the net Sharpe ratio is at or below the best sleeve's on the same span,
- or the deflated Sharpe ratio is below the harness's level.

The arithmetic above gives a small margin (0.68 against 0.63) before costs and before the daily reweighting. From August 2015, when all sleeves trade, the same arithmetic gives (0.98 + 0.54 − 0.11) / √3 ≈ 0.81, below `crypto-vix-calm`'s 0.98. So the claim is likely to fail on the recent span, and it may fail on the full span after costs. A failure would show that the yen sleeve is too weak to add to the mix at an equal share of risk.
