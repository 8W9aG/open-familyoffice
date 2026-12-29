# Quarterly BTC and ETH, scaled by their downside volatility

Draw `draw-1229205616`: a revise draw for a quarterly strategy in the crypto market, on `crypto-vol-managed`. This thesis is committed before any test.

## What failed in `crypto-vol-managed`

`crypto-vol-managed` holds BTC-USD and ETH-USD at inverse-volatility weights, scaled down to 40% a year on their last 90 daily bars. Its record has a net Sharpe ratio of +1.13, and it is a candidate, not a paper trade. Two checks fail:

- **The maximum drawdown** is 61%, over the cap of 50%.
- **The timing.** Its mean return beats 74% of random exposure paths with the same average (p = 0.26). So most of its return comes from holding the coins, not from when it holds them.

The total volatility counts a large gain as risk, as it counts a large loss. So the root holds less of a coin after a quarter of large gains. Its write-up sorts the quarters by trailing volatility. The next-quarter mean return was +16% after the calmest third, +39% after the middle third and +20% after the most volatile third. A scale that cuts the last two thirds gives up return.

The family has since tried a trend condition on two windows, a variance scale on two windows, and hourly bars. None raised the Sharpe ratio over the root's on the same span. None of them changed which returns count as risk.

## The claim

Scale each coin by its downside volatility, which counts only its losing days, and the Sharpe ratio rises above the root's, with a shallower drawdown.

## The mechanism

Sortino and Price (1994) define risk as the shortfall below a reference return, not as the spread around the mean. The downside deviation at a reference of 0 leaves out the gains. When returns are symmetric around 0, it is the volatility divided by √2. With the target divided by the same √2, the two scales then agree, and this rule is the root. They differ only when the last quarter was lopsided:

- **After a quarter of large gains and small losses,** the downside scale holds more than the root.
- **After a quarter of large losses and small gains,** it holds less than the root.

Forced sales drive large crypto losses: leveraged longs are closed out, and the closing sales push the price down further. Such a market stays fragile while lenders and holders rebuild. Large gains come from new buyers, who leave no such damage. If so, the loss half of the variance marks the quarters to avoid, and the gain half doesn't. The losers are the holders who sell in the forced sales, and those who stay fully invested after them.

**What the evidence here says against it.** It is not strong ground, and it is known before the test:

- Baur and Dimpfl (2018) find no clear difference between gains and losses in their effect on Bitcoin's and Ether's later volatility.
- The paper on `crypto-vol-managed-trend` finds the same: a gain's effect less a loss's is −0.002 for Bitcoin (t = −0.13) and −0.004 for Ether (t = −0.31). So the downside half should not forecast volatility better.
- The same paper finds no link between a coin's last 90 days and its next quarter. The downside scale leans towards coins that rose, so it has a little of the trend condition that failed twice.

The review of Baur and Dimpfl says that a downside scale would separate gains from losses, and that no one there tested one. This unit is that test.

## The sources

- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios (`docs/literature/volatility-managed-portfolios.md`). The main source, as for the family: sample end 2015, published 2017.
- Sortino, F. and Price, L. (1994). Performance measurement in a downside risk framework (`docs/literature/sortino-price-downside-risk.md`). They fit a distribution to get the downside deviation. This rule uses the sample's own.
- Baur, D. and Dimpfl, T. (2018). Asymmetric volatility in cryptocurrencies (`docs/literature/asymmetric-volatility-cryptocurrencies.md`).

**The dependency graph.** BTC-USD and ETH-USD have no research report in `docs/tickers/` yet. The rule reads only the coins' own prices, so it rests on no edge.

## The exact rule

- Tickers: BTC-USD and ETH-USD, from Coinbase Exchange. Horizon: quarterly. Benchmark: cash (DTB3), as for the family.
- At the start of each quarter, weight the coins by the inverse of their volatility over 90 daily bars, as the root does.
- Multiply each coin's weight by `min(1, 0.0148 / d)`. `d` is the coin's daily downside deviation over the same 90 bars: the square root of the mean, over all 90 daily changes, of the squared change on the losing days and 0 on the others. 0.0148 is the root's target in those units: 0.40 / √(2 × 365).
- The rest is in three-month Treasury bills. There is no leverage.
- Parameters: `vol_window: 90`, `target_downside: 0.0148`. Both come from the root, and neither is tuned.

One more difference from the root can't be avoided: the root scales the whole book, and this rule scales each coin. The two coins are strongly correlated, so I expect the effect to be small. After the test, I measure it with a control that scales each coin by its total volatility. The control is a diagnostic, not a unit.

The grammar has no downside deviation, so a PR of its own adds the operator `downside` first.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the root's on the same span, by about 0.05, and a drawdown a few points shallower than 61%. I don't expect the drawdown to pass the cap of 50%, because a 90-day window sees a crash only after it starts.

Refuted if either of these holds on the same span:

1. The net Sharpe ratio is not above the root's.
2. The maximum drawdown is not shallower than the root's.

If the control has the same gain as the rule, the gain comes from scaling each coin on its own, and the downside idea is refuted too.
