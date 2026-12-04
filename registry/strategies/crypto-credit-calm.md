# BTC and ETH while high-yield credit spreads aren't widening, checked weekly

Draw `draw-1204045433`: an explore draw for a weekly strategy in the crypto market. This thesis was written before any test.

## The claim

Bitcoin and ether are the most speculative assets that leveraged investors hold. When high-yield credit spreads widen, those investors lose risk-bearing capacity and cut their riskiest positions first. So at the start of each ISO week hold BTC-USD and ETH-USD in equal shares while the ICE BofA US High Yield option-adjusted spread is at or below its level 20 daily observations (about four weeks) earlier, and hold three-month bills while it is above. Out of the market while credit stress builds, the rule avoids part of the coins' worst falls, so its Sharpe ratio is higher and its drawdown smaller than holding both coins always.

## The mechanism

A credit spread is the price that the market asks to carry default risk. It rises when the balance sheets of dealers, funds and leveraged traders shrink, because they then need more pay for each unit of risk. Crypto has no cash flows to anchor its price, and margin on crypto venues is high, so it depends more than other assets on the risk appetite of those same holders. A widening of spreads over a month marks a spell in which risk is being cut, and such spells last for weeks. The rule earns by sidestepping that spell. It loses to holders who keep the coins through it, and it pays them when a widening reverses quickly and the coins rebound while the rule is in bills.

The VIX gate of `crypto-vix-calm` uses the same idea with equity fear and a monthly check. This rule reads the credit market, whose spreads tend to move before and longer than equity volatility, and it checks each week, so it can leave sooner. It is a new family: it isn't a revision of that unit.

## The sources

- Gilchrist, S. and Zakrajšek, E. (2012). Credit spreads and business cycle fluctuations. *American Economic Review* 102(4). Widening corporate credit spreads, mostly their excess bond premium, mark a fall in the risk-bearing capacity of financial intermediaries, and predict weaker activity and asset prices. Their sample isn't about crypto, so the spec doesn't name it as a `source` with dates.
- Adrian, T., Etula, E. and Muir, T. (2014). Financial intermediaries and the cross-section of asset returns. *The Journal of Finance* 69(6). The leverage of broker-dealers prices assets: when it falls, risky assets fall most.
- Iyer, T. (2022). Cryptic connections: spillovers between crypto and equity markets. IMF Global Financial Stability Note 2022/001. Since 2020, crypto moves with risk assets, as `crypto-vix-calm` cites.
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. Crypto returns had little exposure to traditional factors before 2018. That is the contrary view: if it still holds, the credit gate only costs return.

No source tests this exact rule, so the spec sets no `source`, and there is no out-of-sample split by a source's date. The gate and its window are this unit's own.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Coinbase Exchange's daily bars.
- Horizon: weekly. The rule acts on the first bar of each ISO week.
- Data: FRED's BAMLH0A0HYM2, the ICE BofA US High Yield Index option-adjusted spread, daily, read as known then through ALFRED's vintages.
- Signal: hold both coins while `series(fred.BAMLH0A0HYM2) <= lag(series(fred.BAMLH0A0HYM2), month)`, with `month: 20` daily observations of the spread (about four weeks of US trading days).
- Sizing: equal weights, long only. When the gate is shut, the whole book is in bills.
- Benchmark: the default, 1/N of the two coins held long.

## The result expected, and what refutes it

Expected: a total return a little below 1/N's, but a higher Sharpe ratio and a smaller maximum drawdown. The gate should be shut in much of March 2020 and through the spread's widening in 2022.

Refuted if the Sharpe ratio is at or below 1/N's, or if the maximum drawdown isn't smaller than 1/N's. The deflated Sharpe ratio below the harness's level also refutes it as a candidate. Costs that take more than a third of the Sharpe ratio before costs (Carver's limit) would mean the weekly check trades too often for the edge it gives.
