## In brief

- **Claim:** Inverse-volatility weights over three weekly futures sources match `1/N` of the same three on Sharpe ratio and cut its drawdown by 5 points.
- **Rule:** Hold futures risk parity, ES under speculator sentiment and euro futures under speculator extremes, weighted by 1/sigma over 60 bars.
- **Result:** Sharpe +0.61 against buy and hold's +0.44 from 2000 to 2026, with a drawdown of 30% against 52%; paper trade.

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

## The test

`uv run python scripts/backtest_portfolios.py --pull --only futures-weekly-three-sources-invvol` ran the portfolio and `1/N` of the same three sleeves through the harness, from 2000-08-31 to 2026-12-16 (6,645 periods). The record is `backtests/portfolios/futures-weekly-three-sources-invvol.json`.

| | Sharpe over cash (SE) | A year | Volatility | Max drawdown | Mean gross |
| --- | ---: | ---: | ---: | ---: | ---: |
| **This portfolio** | **+0.64** (0.20) | +7.7% | 9.2% | −30.5% | 133% |
| `1/N` of the same three | +0.54 (0.20) | +5.4% | 6.6% | −21.5% | 80% |
| Buy and hold (ES, NQ, ZN, ZB, GC, HG, 6E) | +0.44 | +8.4% | 19.2% | −51.7% | — |
| Best member alone, `futures-risk-parity-commodities-vol-target` (own record, from 2001-09-05) | +0.70 | — | — | −30.8% | — |

**Verdict label: paper trade.** The look-ahead oracle, the deflated Sharpe ratio (**DSR 1.000** against 0.95, over 1 trial), **StepM** (it rejects zero alpha at a family-wise error of 10%), the **excess after costs and tax** (its Sharpe ratio over bills beats buy and hold's by 0.0092 a period), the maximum drawdown cap (30.5% against 50%) and position (133% mean gross exposure) passed. `trading speed` passed: costs take 29% of the Sharpe ratio before costs. Warnings: the tax rules don't cover the euro sleeve's shorts, so the result is before tax for them. Shorts pay a default borrow fee. The lower tail exponent is 2.98 ± 0.16 (#455). The run doesn't cover LTCM and Russia (#557). `1/N` also has the label paper trade.

**The weights.** The mean weights were 63.8% on `futures-risk-parity-commodities-vol-target`, 17.0% on `es-speculator-sentiment` and 19.2% on `euro-futures-speculator-extremes-weekly`. The risk-parity sleeve gave 70% of the return a period (0.000250 of 0.000354), the ES sleeve 18% and the euro sleeve 12%.

**The sleeves on the shared sample.** From each sleeve's book returns in the record, the Sharpe ratios over cash were +0.69, +0.22 and +0.24, at volatilities of 10.0%, 13.8% and 5.7%. The euro sleeve's excess returns had correlations of −0.05 and −0.10 with the other two. The ES sleeve and the risk-parity sleeve had a correlation of +0.36, because both hold ES.

**The climb.** The `#596` pool-score climb chose only the risk-parity sleeve. After it, the ES sleeve raised the pool score by less than one standard error, and the euro sleeve lowered it.

## Did the thesis hold?

**No. The Sharpe half held and the drawdown half failed.** The Sharpe ratio over cash, +0.64, is above `1/N`'s +0.54, by half of one standard error. But the maximum drawdown, 30.5%, is 9.0 points worse than `1/N`'s 21.5%, not 5 points better. So the claim is refuted.

The cause is the drawdown of 2022. The portfolio fell from 2021-12-27 to 2022-10-20. In the same window, the risk-parity sleeve fell 30.3%, because stocks and bonds fell together, and the euro sleeve fell 0.7%. Inverse volatility gave the risk-parity sleeve the most weight, because its volatility target keeps it quiet. Its quiet came from leverage of up to 2 times on a balanced book, not from a small risk of loss in a crash. Inverse volatility reads the past 60 bars only, so it did not see that stocks and bonds could fall together. `1/N` held a third of the capital in each sleeve, and the gated ES sleeve was often in bills, so its mean gross exposure was only 80% against 133% here. The lower exposure gave the smaller drawdown.

This is the opposite of the first trial. There, inverse volatility cut the drawdown because it moved capital away from crypto, the loud sleeve. Here, the sleeve that lost in the crash was the one that inverse volatility thought quiet. The weighting rule cuts drawdown only when the volatile sleeves are also the ones that crash.

Against the best member alone, the portfolio's +0.64 is below +0.70, as expected. The euro sleeve adds a source with no correlation, but at an equal-risk share it adds less than it costs the risk-parity sleeve's weight. The climb agrees.

There is no source date, so there is no `after the source` check.

## The rerun after #3473

`futures-risk-parity-commodities-vol-target` has a buffer. In the first run, it compared its target with the portfolio's net weights, not with its own book (#3473). The rerun on 2026-12-19, as of the record's time, buffers it against its own book. On the same local data, the fix moves the net Sharpe ratio from +0.619 to +0.612 and the turnover from 2.33% to 2.31% of the book a week. Most of the change from the first record (Sharpe +0.64, turnover 4.21%) comes from newer data for `euro-futures-speculator-extremes-weekly`: alone on the portfolio's market, it grows 1.30 times from 2010 to 2026, against 1.43 times in the first run and in its own record of 2026-12-16. Two local stores give the newer series. The tax check now passes. The verdict is still **paper trade**.

## What it had to do without

- Every contract is Yahoo's continuous front month, back-adjusted at each roll by the harness. A broker's own continuous series could change the volatilities that set the weights.
- A portfolio spec can't name its family (#1554), so the DSR counts 1 trial, not the family's. The sleeves were also chosen with their results known.
- The euro sleeve is short at times, and the tax rules don't cover shorts, so its part of the result is before tax.

## Literature issues opened

None. The method sources have pages in `docs/literature/`. The members' sources have open issues: #1800 (Tornell and Yuan 2012) and #1830 (Wang 2003). The paper issue for this unit is #3324.
