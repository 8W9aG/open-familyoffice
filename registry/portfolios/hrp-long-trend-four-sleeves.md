# Long-only trend, equity, credit and crypto sleeves under hierarchical risk parity

Draw `draw-1208184208`: a revise draw for a quarterly portfolio in the fx market. It revises `hierarchical-risk-parity`, as a new trial in the same family. This thesis was written before any test of the portfolio.

## In brief

- **Claim:** Hierarchical risk parity needs sleeves that differ and earn, so four long-only sleeves beat the six of `hierarchical-risk-parity`.
- **Rule:** Each month, hold `time-series-momentum-long-nofut`, `volatility-managed-spy`, `hyg-lending-standards` and `crypto-vol-managed`, weighted by hierarchical risk parity over 120 daily bars.
- **Result:** Sharpe +0.64 against buy and hold's +0.56 from 1993 to 2026, with a drawdown of 17% against 84%; candidate.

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

## The test

I ran `scripts/backtest_portfolios.py --only hrp-long-trend-four-sleeves` once, on 2026-12-08. The run also evaluates `1/N` of the same four sleeves. It covers 1993-02-01 to 2026-12-07 (9,989 periods), after costs and before UK tax, with bills (`DTB3`) on idle cash.

## The result

**Verdict: `candidate`.** It passes the look-ahead oracle, the deflated Sharpe ratio (0.999, over 1 trial), StepM on alpha and the position check (a mean gross exposure of 73%). It fails one check that decides the verdict: its mean return is 0.0179% a period below buy and hold's. Buy and hold is far riskier, but against buy and hold at the same exposure the portfolio still trails, by 0.0090% a period.

| Portfolio | Return a year | Volatility | Sharpe over bills | Drawdown | Market beta | Mean gross |
| --- | --- | --- | --- | --- | --- | --- |
| **`hrp-long-trend-four-sleeves`** | +6.8% | 7.7% | +0.57 | 18% | +0.30 | 73% |
| `1/N` of the same four sleeves | +9.7% | 9.9% | +0.73 | 26% | +0.29 | 54% |
| `hierarchical-risk-parity` (its record) | +5.0% | 8.7% | +0.32 | 22% | +0.28 | 81% |
| Buy and hold | +10.3% | 18.5% | +0.48 | 55% | | 100% |

The standard error of each of the first two Sharpe ratios is 0.17. So the gap to the parent is about 1.5 of one ratio's standard errors, and the gap to `1/N` is about 1. I ran no paired test of either gap.

Each sleeve's mean weight, and its part of the mean return a period:

| Sleeve | Mean weight | Return a period |
| --- | --- | --- |
| `time-series-momentum-long-nofut` | 56.7% | +0.0130% |
| `volatility-managed-spy` | 23.8% | +0.0074% |
| `hyg-lending-standards` | 18.2% | +0.0019% |
| `crypto-vol-managed` | 1.3% | +0.0018% |

The same spans for the parent show where the gain comes from:

| Span | This portfolio: return, Sharpe, drawdown | Parent: return, Sharpe, drawdown |
| --- | --- | --- |
| 1993 to June 2007, before `HYG` | +8.0%, +0.54, 16% | +8.6%, +0.47, 14% |
| July 2007 to 2015 | +5.7%, +0.65, 11% | +4.3%, +0.63, 13% |
| 2016 to 2026, with crypto | +6.1%, +0.53, 18% | +1.0%, −0.13, 22% |

### Did the thesis hold?

**Yes, on all four conditions set before the test.**

1. The Sharpe ratio is +0.57, above the parent's +0.32, and close to the +0.55 expected.
2. StepM on alpha at 10% rejects zero. The parent's didn't.
3. The drawdown is 18%, less than the parent's 22%. It ran from 2020-02-19 to 2020-03-23, the Covid crash.
4. The drawdown is less than the 26% of `1/N`.

Three limits apply:

- **The gain over the parent is mostly from 2016.** Before that, the two Sharpe ratios are close. The parent did badly in those last years, and I chose the new sleeves after I saw their records over the same years.
- **HRP adds no return for its risk over `1/N`.** `1/N` has the higher Sharpe ratio, +0.73 against +0.57. Crypto carries 63% of the risk of `1/N`, so that lead rests mostly on one asset's good decade. HRP gives crypto 1.3% of the capital, so it avoids that bet and most of its gain.
- **The factor model finds no clear alpha.** The alpha on the five factors and momentum is +0.6% a year, with a standard error of 0.8%. StepM tests another alpha, so its pass isn't proof against these factors.

Costs take 5% of the Sharpe ratio before costs, and turnover is 0.010 a period against the parent's 0.027.

## What it did without

- **A family in the spec (#1554).** The deflated Sharpe ratio counts 1 trial. The family has 2, and the choice of the sleeves isn't counted at all.
- **All four sleeves before 2016.** `hyg-lending-standards` starts in 2007 and `crypto-vol-managed` in 2016, so the tree has two sleeves until 2007.
- **A horizon for each sleeve.** The portfolio reads its two quarterly rules each month.
- **A regulated venue for the currency pairs.** EURUSD and USDJPY are interbank quotes. USDJPY also earns no carry in 659 of its 4,457 held periods, because a rate wasn't known yet.

## Datasets that would make it better

Both are under `wanted` in the spec:

- **ICE BofA US High Yield total return (paid):** the credit sleeve from 1986, not 2007.
- **A Japanese short rate for the 1990s (free):** the carry that USDJPY lacks in its early years.

## Literature issues opened

None. `docs/literature/` covers the first three sources, and #1628 tracks Lown and Morgan (2006).

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.61 to +0.64, the maximum drawdown from 19% to 17%, and the turnover from 0.98% to 0.96% a period. The verdict stays "candidate". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +7.14% | +7.14% |
| Sharpe ratio, net | +0.637 | +0.637 |
| Maximum drawdown | -17.2% | -17.2% |
| Costs, of capital | 51.9% | 52.1% |
| Deflated Sharpe ratio | 1.000 | 1.000 |

The verdict does not change.
