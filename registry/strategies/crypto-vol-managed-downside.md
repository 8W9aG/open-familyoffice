# Quarterly BTC and ETH, scaled by their downside volatility

Draw `draw-1229205616`: a revise draw for a quarterly strategy in the crypto market, on `crypto-vol-managed`. This thesis is committed before any test.

## In brief

- **Claim:** Counting only the losing days as risk, not the gains, makes a volatility-managed BTC and ETH book earn more per unit of risk, with a shallower drawdown.
- **Rule:** Each quarter, hold BTC-USD and ETH-USD by inverse 90-day volatility, each scaled by min(1, 0.0148 / its daily downside deviation), and bills for the rest.
- **Result:** Sharpe +1.11 and +50.9% a year, against bills' +2.4% a year, from 2016 to 2026, with a drawdown of 63%; candidate.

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

## The test

`scripts/backtest.py crypto-vol-managed-downside`, one run, from 2016-01-02 to 2026-12-28 (4,014 days, 44 quarters). The operator `downside` landed first, in #4909. The returns, Sharpe ratios and drawdowns are net of costs and before UK tax. Only the verdict's excess over bills is after UK tax.

**The verdict is candidate.** The DSR is 0.975 over the family's 8 trials, and the mean excess over bills after costs and tax is positive. The same two checks fail as for the root. The drawdown is 62.7%, over the cap of 50%. The book is no pool candidate, because it beats only 57% of random exposure paths with the same average (p = 0.43). The root beats 74%.

Each row below has the same days and the same costs. The root and the variance member ran again to 2026-12-28, so their figures differ a little from their records. These reruns, and the control, are diagnostics and not trials.

| Run | Sharpe | A year | Volatility | Max drawdown | Mean gross exposure |
| --- | --- | --- | --- | --- | --- |
| This rule: each coin by its downside deviation | +1.11 | +50.8% | 47.1% | −62.7% | 68% |
| `crypto-vol-managed`: the book by its volatility | +1.15 | +53.3% | 46.6% | −61.1% | 66% |
| The control: each coin by its total volatility | +1.15 | +50.1% | 43.4% | −57.4% | 64% |
| `crypto-vol-managed-variance`: the book by its variance | +1.16 | +40.5% | 34.5% | −53.2% | 47% |

## Whether the thesis held

**The thesis is refuted, on both of its conditions.** The Sharpe ratio is below the root's, not above it, and the drawdown is deeper, not shallower. The Sharpe gap to the root is small: −0.04, with a standard error of 0.04 (p = 0.30). So the test shows no gain. It doesn't show that the downside scale is worse.

**The control points at the downside measure.** Scaling each coin on its own costs nothing in Sharpe ratio, and it cuts the drawdown by 4 points against the root. The downside measure then gives back those points and more: its drawdown is 5 points deeper than the control's. The Sharpe gap to the control is also −0.04, and also within its error (p = 0.30).

**The mechanism failed where it had to work.** The rule and the control differ only when a coin's last quarter was lopsided. I compared their exposures at the start of each quarter, and the control's return in that quarter for each unit of exposure:

| The rule's exposure against the control's | Quarters | Mean return | Median return | Quarters that rose |
| --- | --- | --- | --- | --- |
| More than 5% larger | 21 | +20% | −6% | 9 |
| Within 5% | 15 | +38% | +32% | 9 |
| More than 5% smaller | 8 | +18% | +9% | 6 |

If gains didn't mark danger, the first row would be the best one. It has the lowest median. The rank correlation between the tilt and the return is −0.12 (p = 0.46), so there is no link that 44 quarters can show. The largest tilt was in the first quarter of 2018. The boom of late 2017 had large gains and smaller losses, so the rule held half as much again as the control, and lost 27% against the control's 18%. The second largest, in the first quarter of 2021, paid: +101% against +76%.

This agrees with the evidence that the thesis named against itself. Gains and losses raise these coins' later volatility about equally, so leaving out the gains leaves out a part of the information on risk. This sample gives no reason to trust large gains more than large losses.

## What it did without

- **More quarters.** There are 44, and the rule differs clearly from the control in 29 of them. One quarter, such as the first of 2018, can move the result.
- **Failed coins.** Bitcoin and Ether are the two that survived and grew. Baur and Dimpfl find the opposite asymmetry in most smaller coins. There, a downside scale would differ more from a total one. This test says nothing about them.
- **A weight by downside deviation.** The weights between the two coins still use total volatility, to change one thing at a time.

The family's seven revisions have now changed the measure of risk, its window, its speed, the coins or a trend condition. None has beaten the root's Sharpe ratio on the same span by more than noise. The drawdown fell clearly only in the variance member, which holds less crypto. So a further revision should add a source of return that doesn't fall with crypto, not one more scale.

## Literature issues opened

None. `docs/literature/` already covers each source.
