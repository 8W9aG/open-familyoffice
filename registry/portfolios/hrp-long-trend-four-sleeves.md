# Long-only trend, equity, credit and crypto sleeves under hierarchical risk parity

Draw `draw-1208184208`: a revise draw for a quarterly portfolio in the fx market. It revises `hierarchical-risk-parity`, as a new trial in the same family. This thesis was written before any test of the portfolio.

## What failed in `hierarchical-risk-parity`

`hierarchical-risk-parity` weights six strategies by hierarchical risk parity (HRP) over 120 daily bars. Its record of 2026-12-08 covers 1993-02-01 to 2026-12-07. It has a Sharpe ratio of +0.32 over bills (+5.0% a year, a drawdown of 22%), against buy and hold's +0.48. Its verdict is `candidate`. Four faults stand out:

- **Most of the capital is in a rejected rule.** `time-series-momentum` has a mean weight of 53.6%. It goes short, and its Sharpe ratio alone is +0.28. Its family's later trials found that the short side and the unadjusted futures (`GC`, `CL`) cost it return.
- **Two more sleeves add nothing.** `bond-risk-premia` and `crypto-momentum` are also rejected. Together they have 4.2% of the weight and almost no return.
- **Three sleeves hold only SPY.** `equity-premium-timing`, `macro-cues` and `volatility-managed-spy` split one exposure. The tree spends its splits on copies of one asset.
- **No alpha.** StepM on alpha doesn't reject zero, and the alpha on the five factors and momentum is −0.9% a year, with a standard error of 1.1%.

It also acts each week, because `crypto-momentum` is weekly and a portfolio acts at its finest sleeve's horizon.

## The claim

HRP needs sleeves that differ and that each earn a return. With one long-only trend sleeve, one equity sleeve, one credit sleeve and one crypto sleeve, acting monthly, HRP has a higher Sharpe ratio than `hierarchical-risk-parity`, and StepM rejects zero alpha.

## The mechanism

HRP reads risk only. It gives the most capital to the calmest branch of the tree, whatever that branch earns (López de Prado, 2016). So the choice of the calm sleeve decides the return:

- **The calm sleeve changes.** `time-series-momentum-long-nofut` (monthly) takes the place of `time-series-momentum`. It holds each of nine ETFs and currency pairs, EURUSD and USDJPY among them, while its 252-day return is positive. It has no short side and no futures. Trend pays because investors react slowly to news at first, and hedgers pay others to take the risk (Moskowitz, Ooi and Pedersen, 2012). Those who sell early and those who hedge lose to it. This is the sleeve that keeps the portfolio in the fx market.
- **One equity sleeve.** `volatility-managed-spy` (monthly) holds less SPY after volatile months (Moreira and Muir, 2017).
- **One credit sleeve.** `hyg-lending-standards` (quarterly) holds HYG while banks ease their lending standards (Lown and Morgan, 2006). It is calm, so HRP gives it much capital, and it is in bills when credit tightens.
- **One crypto sleeve.** `crypto-vol-managed` (quarterly) holds BTC-USD and ETH-USD at a volatility target of 40%. HRP keeps its weight small.
- **Fewer trades.** The finest horizon is now monthly, not weekly, so the portfolio trades less and `volatility-managed-spy` acts at its own horizon.

## Sources

- López de Prado (2016), `docs/literature/hierarchical-risk-parity.md`: the weighting. Its evidence is a simulation, so it has no sample end. The first version is dated 25 December 2015.
- Moskowitz, Ooi and Pedersen (2012), `docs/literature/time-series-momentum.md`: the trend sleeve. Its sample ends in 2009.
- Moreira and Muir (2017), `docs/literature/volatility-managed-portfolios.md`: the equity sleeve, and the idea of the crypto sleeve. The sleeves' specs give its sample end as 2015.
- Lown and Morgan (2006): the credit sleeve, through `hyg-lending-standards`. Issue #1628 tracks its review.

## Hindsight, stated before the test

I chose the sleeves after I read their own records over the same years: Sharpe ratios of +0.45, +0.53, +0.58 and +1.07 alone. A pool of sleeves picked for good records has a good record, so a higher Sharpe ratio than the parent's is weak evidence. `time-series-momentum-long-nofut` is itself one of 17 trials, and its verdict is `rejected`, because its deflated Sharpe ratio is 0.708. The sister revision `inverse-volatility-four-assets` is known too: its `1/N` mix beat its inverse-volatility weights, because an idle sleeve's capital went to SPY. The same can happen here. The trend sleeve is in the market 96% of the time, so it should take much of that capital in place of SPY.

## The exact rule

- **Strategies:** `time-series-momentum-long-nofut`, `volatility-managed-spy`, `hyg-lending-standards` and `crypto-vol-managed`.
- **Weighting:** `hrp` with `window: 120`, both as in the parent, so that the sleeves are the only change to the spec.
- **Horizon:** monthly, the finest of the four. The two quarterly rules are read monthly inside the portfolio.
- **Family:** `hierarchical-risk-parity`, in words only. A portfolio spec can't name a family yet (#1554), so the harness counts 1 trial where the family has 2.
- **One run.** I test no other window, weighting or set of sleeves for this draw. The harness's `1/N` mix of the same four sleeves is a baseline, not a candidate.

## The result expected, and what refutes it

I expect a Sharpe ratio over bills of about +0.55, a drawdown of less than 22%, and a lower return than `1/N`, which gives crypto a quarter of the capital.

The thesis is refuted if any of these is true:

- The Sharpe ratio over bills is at or below the parent's +0.32.
- StepM on alpha at a family-wise error of 10% doesn't reject zero.
- The drawdown is deeper than the parent's 22%.
- The drawdown is no smaller than that of `1/N` of the same four sleeves. HRP's claim is less risk out of sample, so it must show that at least.

I also report the Sharpe ratio against `1/N`. If `1/N` is higher, HRP adds no return for its risk, and the write-up says so.
