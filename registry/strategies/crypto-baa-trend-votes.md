# BTC and ETH with two votes, a calm Baa spread and the coin's own trend, checked weekly

Draw `draw-1224043727`: a revise draw for a weekly strategy in the crypto market, which drew `crypto-baa-regime`. This unit is trial 6 of the family `crypto-credit-calm`. This thesis was written before any test.

## What failed in `crypto-baa-regime`

Its gate held BTC-USD and ETH-USD only while the 20-day mean of the Baa spread (`fred/BAA10Y`) was at or below its 250-day mean. Its write-up and the two later trials found two failures:

1. **The gate is slow to open.** It was shut in much of the rallies of 2019, 2020 and 2025, so the Sharpe ratio, +0.92, was below 1/N's +0.98.
2. **The gate can't see a fall that starts inside crypto.** The maximum drawdown was 76%, over the verdict's cap of 50%. `crypto-nfci-turn` read wider US financial conditions, and was open for three quarters of 2018, when the coins fell most.

`crypto-baa-turn` changed the gate on the same spread, and `crypto-nfci-turn` changed the US series. Neither passed. The write-up of `crypto-nfci-turn` said that a further trial needs an input that sees stress inside crypto.

## The claim

The coin's own price is the simplest input that sees stress inside crypto. So keep the drawn unit's credit gate as it is, but give it only half of the decision. At the start of each ISO week, each coin gets half of its equal share for each of these that is true:

- the 20-day mean of the Baa spread is at or below its 250-day mean, as in `crypto-baa-regime`;
- the coin's close is above its own mean over its last 200 daily closes.

The rest is in three-month bills. The claim is that the Sharpe ratio is then above both 1/N's and `crypto-baa-regime`'s, and the maximum drawdown is smaller than both.

## The mechanism

The credit vote is the family's. A spread widens when dealers, funds and leveraged traders have less balance sheet, and they cut their riskiest positions first. The trend vote marks a fall that starts in crypto, such as the end of the boom in 2018, which US credit doesn't show. Slow news and forced sales by holders on margin make such a fall last for months. The trend vote also answers the first failure. After a stress, a coin can cross its own mean while the spread is still above its one-year mean, and half of the share is then back in.

A vote of half each is used, not `and` or `or`. An `and` misses more of the recoveries, which was the first failure. An `or` holds the full share through 2018, which was the second.

The losers are the leveraged holders who must sell into a fall, and the holders who wait for calm to buy back.

## What was known before the test

This isn't a blind test. The registry already shows that a 200-day trend vote helped a gate on the same two coins. `crypto-nasdaq-trend-two-votes` uses the same half-and-half votes with the Nasdaq-100 in place of credit, monthly. Its Sharpe ratio was +1.16 against 1/N's +0.98, with a drawdown of 69%. `crypto-real-yield-or-trend-6m` pairs a trend with real yields. Those units are in other families, so this family's deflated Sharpe ratio doesn't count them, and it understates the search. A good result here must also show that the credit vote adds something to the trend vote.

## The sources

- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. It finds time-series momentum in the coins, which supports the trend vote. It also finds little exposure to traditional factors, which is a view against the credit vote.
- Faber, M. (2007). A quantitative approach to tactical asset allocation. The mean over about 10 months as a trend filter.
- Gilchrist, S. and Zakrajšek, E. (2012). Credit spreads and business cycle fluctuations. *American Economic Review* 102(4). Cited by the family.
- Adrian, T., Etula, E. and Muir, T. (2014). Financial intermediaries and the cross-section of asset returns. *The Journal of Finance* 69(6). Cited by the family.

This is an unattended run, so no source was read again (#1528). No source tests the two votes together. So the spec sets no `source`, and there is no date to split at.

## What the dependency graph says

`docs/tickers/` has no report on BTC-USD, ETH-USD or `BAA10Y`. The build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) suggests no edge onto either coin. This rule uses no edge.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Coinbase's daily bars.
- Horizon: weekly. The rule acts on the first bar of each ISO week.
- Data: FRED's `BAA10Y`, daily, read as known then through ALFRED's vintages.
- Vote A: `mean(series(fred.BAA10Y), smooth) <= mean(series(fred.BAA10Y), year)`, with `smooth: 20` and `year: 250`, the drawn unit's values.
- Vote B, for each coin: `price > mean(price, window)`, with `window: 200` daily closes. This is the common value, and it isn't searched.
- Sizing: equal weights, long only, with no `when`. The `scale` is 1 − (1 − A)/2 − (1 − B)/2, so a coin's share is 1/2, 1/4 or 0 of the book. The parameters `one: 1` and `two: 2` only spell this formula.
- Benchmark: the default, 1/N of the two coins held long.
- Family: `crypto-credit-calm`.

## The result expected, and what refutes it

Expected: a mean exposure near 60%, near the drawn unit's 59%. The book should be at most half in for most of 2018 and nearly out in 2022, and at least half in for most of 2019 and 2020. The drawdown should be 55% to 70%, so the cap of 50% is likely to fail still.

Refuted if any of these is true:

- the Sharpe ratio is at or below 1/N's, or at or below `crypto-baa-regime`'s on the same data;
- the maximum drawdown isn't smaller than both of theirs.

A deflated Sharpe ratio below the level 0.95 over the family's six trials refutes it as a candidate.
