## The draw

Draw `draw-1217011348`: a revise draw for a portfolio in the futures market at the weekly horizon, on `inverse-volatility`. This thesis is committed before any test.

This is a new trial in the family of `inverse-volatility`. A portfolio spec can't name its family yet (#1554), so the harness counts 1 trial, not the family's count.

## What failed in the last trials

`inverse-volatility` holds six multi-asset strategies, weighted by 1/sigma over 60 bars and rebalanced weekly. Its own claim held against `1/N` of the same six: a Sharpe ratio over cash of +0.62 against +0.60, and a drawdown of 16.5% against 26.2%. But it failed the excess after costs and tax against buy and hold. Its write-up names two faults of the pool. Three sleeves were SPY timing rules with a capital overlap near 1.00, so the pool had fewer sources than sleeves. And it held rejected sleeves, such as `bond-risk-premia`. The `#596` climb kept only three of the six sleeves.

The first revision, `inverse-volatility-four-assets`, kept one sleeve per asset class. Its Sharpe ratio over cash was +0.45 against buy and hold's +0.48, with a drawdown of 44%. One of its sleeves was crypto, and the inverse-volatility rule could not stop a volatile sleeve that lost in one crash from setting the drawdown.

## The claim

Inverse-volatility weights over three weekly futures strategies, each with a different source of return, give a Sharpe ratio over cash at or above that of `1/N` of the same three, and a maximum drawdown at least 5 percentage points lower than `1/N`'s. This is the first trial's claim, tested on a pool with no overlap and no sleeve below the line.

## The mechanism

The three sources are these:

1. `futures-risk-parity-commodities-vol-target`: the premia of stocks, bonds, gold and copper, held with balanced risk at a 10% volatility target (Asness, Frazzini and Pedersen 2012). The losers are holders who take concentrated equity risk and accept a lower return per unit of risk.
2. `es-speculator-sentiment`: ES while large speculators' net long share is above its three-year mean (Wang 2003). The losers are the hedgers who pay speculators to take the other side.
3. `euro-futures-speculator-extremes-weekly`: euro futures in the direction of speculators at their extremes (Tornell and Yuan 2012). The losers are the same kind of hedgers, in a currency, not in stocks.

The euro sleeve trades a currency that has a low correlation with stocks, so it adds a source of return that the first trial did not have. The two gated sleeves hold bills part of the time. The harness gives a sleeve in bills weight 0, so the other sleeves then take the capital.

Inverse volatility reads no means. Its risk is that a quiet sleeve that earns little takes the capital (the failure of `shrunk-min-variance`). The selection line below keeps out the quietest weekly futures sleeve, `copper-gold-treasuries-band`. The euro sleeve is quiet too (a drawdown of 14%), but it earns a Sharpe ratio over cash of +0.24, about the same as the ES sleeve.

With three sleeves at equal risk and correlations near 0, the portfolio's Sharpe ratio is about the sum of the three Sharpe ratios divided by the square root of 3: (0.70 + 0.24 + 0.24) / 1.73 = +0.68. `1/N` gives each sleeve the same capital, not the same risk. Then the sleeve with the most volatility, the ES sleeve when it holds, sets more of the risk. So inverse volatility should beat `1/N` on Sharpe ratio. It should not beat the best member alone (+0.70), unless the correlations are negative.

## The sources

- The first trial's write-up, `registry/portfolios/inverse-volatility.md`, and its literature: Maillard, Roncalli and Teïletche (2010) (`docs/literature/equal-risk-contribution.md`), Kan and Zhou (2007) (`docs/literature/parameter-uncertainty-kan-zhou.md`) and Carver (2015) (`docs/literature/systematic-trading-carver.md`). These are method sources, with no sample end that bears on this pool, so no after-source date is set.
- The members' own write-ups for their sources.

## A selection to declare

I chose the three sleeves with their results known on this same sample. Before I chose, I read the recorded Sharpe ratios over cash (`strategy, net`) of the 23 weekly strategies in the registry that trade futures. The rule was: one member per family, the member with the highest recorded Sharpe ratio, kept if that is at least +0.20.

| Sleeve | Family | Sharpe over cash (own record) |
| --- | --- | ---: |
| `futures-risk-parity-commodities-vol-target` | `futures-risk-parity-vol-target` | +0.70 |
| `euro-futures-speculator-extremes-weekly` | `eurusd-speculator-extremes` | +0.24 |
| `es-speculator-sentiment` | (its own) | +0.24 |

The sibling `futures-weekly-three-families-minvar` used a line of +0.10. I chose +0.20 to keep out the quiet, low-return sleeve that inverse volatility would give the most weight. With +0.10, the pool would also hold `index-futures-vix-spike` (+0.16) and `copper-gold-treasuries-band` (+0.10). The line is a choice made with the results known. So this test is not out of sample, and the members' DSRs and this portfolio's DSR are too generous.

## What the dependency graph says

The tickers are ES, NQ, ZN, ZB, GC, HG and 6E. `docs/tickers/ZB.md`, section 4, says that the latest build has no usable edge for ZB. `docs/tickers/NQ.md` says the same for NQ. ES, ZN, GC, HG and 6E have no report. The portfolio uses no graph edge.

## The exact rule

- `weighting: inverse_volatility`, `window: 60` (each sleeve's last 60 bars of book returns), as in the first trial.
- Members: `futures-risk-parity-commodities-vol-target`, `es-speculator-sentiment`, `euro-futures-speculator-extremes-weekly`.
- A sleeve in bills has weight 0. If no sleeve has a position, the weights are equal.
- The harness's default venue, costs and tax.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash from +0.55 to +0.70, above `1/N`'s of the same three, and a drawdown below 25%.

Refuted if the Sharpe ratio over cash is below `1/N`'s of the same three, or if the maximum drawdown is not at least 5 percentage points lower than `1/N`'s. I also report the result against the best member alone (+0.70). I expect the portfolio to be below it, so a result below it does not refute the claim.
