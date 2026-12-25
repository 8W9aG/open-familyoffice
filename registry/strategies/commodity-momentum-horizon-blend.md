# Commodity futures trend, sized by a blend of 3-, 6- and 12-month trends, held a quarter

Draw `draw-1219093559`: a revise draw for `commodity-momentum-vol-managed` (`strategies`, `futures`, `quarterly`). This unit is a new trial in `family: commodity-momentum`, the family of `commodity-momentum-vol-managed`. The family had seven trials before this one, so this is trial 8. The earlier units stay published as they are. This thesis is committed before any test.

## In brief

- **Claim:** Sizing seven commodity futures by how many of their 3-, 6- and 12-month trends are up beats ranking them, and beats one 12-month trend.
- **Rule:** Each quarter, hold each future with a 63-, 126- or 252-day return above zero, by inverse volatility, at most 20%, at 10% volatility, times the share of the three that are up, else bills.
- **Result:** Return +6.1% a year against bills' +1.8% from 2001 to 2026, Sharpe +0.53, with a drawdown of 28%; rejected.

## What failed in `commodity-momentum-vol-managed`

`commodity-momentum-vol-managed` held up to the top three of seven futures (`GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS`, `LE`) by six-month return over volatility, with a 10% volatility target. It was `rejected`. Its write-up gives three causes:

1. **The cross-sectional sort lost money before costs.** The contracts that it selected earned 1.31% a quarter less than the contracts that it did not select (t = −1.46). Trial 2's 12-month sort also had a negative spread (−0.56% a quarter). So the ranking step took away return in both trials.
2. **One lookback, one bet.** A single six-month signal turned the book over in each change of trend at that horizon. The 2009–2019 commodity bear market gave −2.99% a year.
3. **The deflated Sharpe ratio failed** (0.303 against 0.95), and so did StepM.

`commodity-momentum-tsmom` (trial 4) removed the sort and held every future with a positive 12-month return. It had the best Sharpe ratio of the family, but it was also `rejected` on the deflated Sharpe ratio. It used one lookback only.

## The claim

A long-only trend rule on the same seven futures, with no cross-sectional sort, that sizes each future by how many of its 3-, 6- and 12-month trends are up, has a higher Sharpe ratio after costs than `commodity-momentum-vol-managed` and `commodity-momentum-tsmom`, with a smaller drawdown.

## The mechanism

Moskowitz, Ooi and Pedersen (2012, `docs/literature/time-series-momentum.md`) find that a future's own past return predicts its next returns for up to 12 months. The proposed cause is slow reaction to news, and hedgers who pay speculators to take risk. In commodity futures, producers who hedge are the side that pays. Hurst, Ooi and Pedersen (2017, `docs/literature/century-of-trend-following.md`) use an equal mix of three lookbacks in place of one. Each lookback catches trends of a different length, so the mix changes its position in steps, and a turn at one horizon changes only a third of the position. This addresses cause 2 above.

The rule does not rank one future against another, so cause 1 can't occur: each future is judged only by its own trend. A future with one of three trends up is held at a third of its weight, so a weak trend gets a small position.

Volatility targeting at 10% (Harvey et al. 2018, `docs/literature/impact-of-volatility-targeting.md`) keeps the book small when the markets are turbulent, as in trial 3.

## The sources

- **Main source:** Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* 44(1), 15–29 (`docs/literature/century-of-trend-following.md`). Its sample ends in 2016, and it was published in 2017. The backtest is split at that date.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum (`docs/literature/time-series-momentum.md`).
- Harvey, C. R. et al. (2018). The impact of volatility targeting (`docs/literature/impact-of-volatility-targeting.md`).
- Carver, R. (2023). *Advanced Futures Trading Strategies* (`docs/literature/advanced-futures-trading-strategies.md`), on blends of trend speeds.

**A change from the source.** Hurst et al. mix 1-, 3- and 12-month lookbacks, rebalanced each month. This draw rebalances each quarter, and a one-month signal is about a third of the holding period, so this rule uses 3-, 6- and 12-month lookbacks (63, 126 and 252 bars). The six-month lookback is that of trial 3, and the 12-month lookback is that of trials 2 and 4. Hurst et al. also go short. This rule is long only, as all the family's recent trials are, and holds bills in place of a short. These choices are made before the test, and the lookbacks are not tuned.

## The dependency graph

Of the seven futures, only `ZC` has a research report (`docs/tickers/ZC.md`, `data_through: 2026-12-11`). Its section 4 says that the latest build has no usable edge for `ZC`. The rule uses no edge from the graph.

## The exact rule

- Family: `commodity-momentum` (trial 8).
- Tickers: `GC`, `SI`, `HG`, `ZC`, `ZW`, `ZS`, `LE`.
- Horizon: `quarterly`. Benchmark: `cash` (`DTB3`).
- Parameters: `fast: 63`, `medium: 126`, `slow: 252`, `vol_window: 126`, `cap: 0.20`, `target_vol: 0.10`, `zero: 0`, `three: 3`.
- Condition (`when`): at least one of the 63-, 126- and 252-bar returns is above zero.
- Sizing: long, weighted by inverse 126-bar volatility, at most 20% for each future, scaled down to a 10% annual volatility on the last 126 bars.
- Scale (`scale`): each held future's weight is multiplied by the count of its three returns above zero, divided by 3. So the scale is 1/3, 2/3 or 1. The rest earns bills.

## The result expected, and what refutes it

Expected: a Sharpe ratio after costs above both `commodity-momentum-vol-managed` and `commodity-momentum-tsmom`, a maximum drawdown below theirs, and lower costs as a share of gross Sharpe than trial 3, because the position moves in steps of a third. Over eight trials, a deflated Sharpe ratio of 0.95 is unlikely with seven futures and unadjusted Yahoo rolls (#464).

Refuted if the mean excess return over bills after costs and tax is at or below zero. Refuted as an improvement if its Sharpe ratio after costs is not above both trial 3's and trial 4's. The thesis also fails if the span after 2016 (after the source) has a Sharpe ratio at or below zero.

## The result

The test: `scripts/backtest.py commodity-momentum-horizon-blend`, on Yahoo Finance's continuous front-month daily bars for the seven futures, from 2001-10-02 to 2026-12-18 (6,353 periods, 25.2 years, after the 252-bar warm-up). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR's US futures commissions and half the range-estimated spread, UK tax applies, and the benchmark is `cash`. Then `scripts/backtest.py commodity-momentum-horizon-blend --family` reran the seven earlier members, so each record counts the family's 8 trials (#1256). No earlier member's verdict changed: all eight are `rejected`.

**Verdict label: rejected.** The only check that decides the verdict and fails is the deflated Sharpe ratio: 0.236 against 0.95, over 8 trials. Excess after costs and tax, StepM, the maximum drawdown cap, the pool candidate check, tax and regulated venues all pass. The warnings: trading speed passes (costs take 21% of the Sharpe ratio before costs), the after-the-source check holds, and the lower tail exponent is 2.79 ± 0.16. The data-quality and bad-tick warnings of the family's earlier records remain.

| After costs and before UK tax | `commodity-momentum-horizon-blend` (trial 8) | `commodity-momentum-vol-managed` (trial 3) | `commodity-momentum-tsmom` (trial 4) |
| --- | --- | --- | --- |
| A year | +6.3% | +7.5% | +6.4% |
| Volatility | 8.6% | 11.1% | 10.2% |
| Sharpe ratio | +0.55 | +0.54 | +0.49 |
| Maximum drawdown | −27.9% | −27.8% | −36.6% |
| Costs (of capital / of Sharpe before costs) | 107.5% / 21% | 157.7% / 22% | 117.0% / 22% |
| Deflated Sharpe ratio (8 trials) | 0.236 | 0.263 | 0.154 |
| Mean gross exposure | 54% | 63% | 58% |

Bills earned +1.8% a year over the span. Trial 3's figures are from its refreshed record, which starts in 2001-04, six months before this unit's.

**After the source.** Hurst, Ooi and Pedersen's sample ends in 2016. Before 2017 the Sharpe ratio was +0.71 (3,845 periods). After it, the Sharpe ratio was +0.83 (2,508 periods), with a mean excess over bills of +0.019% a period. So the trend did not weaken after the source.

**Subperiods**, from the record's daily returns (return a year, and Sharpe ratio of the excess over bills):

| Span | Trial 8 | Trial 3 | Trial 4 |
| --- | --- | --- | --- |
| 2001–2008 | +10.6%, +0.83 | +9.8%, +0.64 | +11.2%, +0.74 |
| 2009–2019 | +1.4%, +0.16 | +1.7%, +0.18 | +0.4%, +0.01 |
| 2020–2026 | +9.7%, +0.69 | +14.5%, +0.88 | +11.4%, +0.72 |

**Did the thesis hold?** Partly.

- The mean excess over bills after costs and tax is above zero, and the span after 2016 has a positive Sharpe ratio. So the rule is not refuted.
- Its Sharpe ratio after costs is above both trial 3's and trial 4's, as the thesis expected. But the margin over trial 3 is +0.01, far inside the error of a Sharpe ratio over 25 years (about ±0.2). So this is no evidence that the blend is better.
- Its drawdown is not below trial 3's (27.9% against 27.8%). It is below trial 4's 36.6%.
- Costs as a share of the Sharpe ratio before costs fell only from 22% to 21%. In dollars they fell by a third against trial 3, because the book is smaller (54% mean gross exposure), not because it trades in steps.
- The blend did not fix the 2009–2019 bear market: it earned +1.4% a year then, about the same as trial 3.

The main gain is lower volatility (8.6% against 11.1%) for about the same Sharpe ratio. The scale holds less of a future whose trends disagree, so the book is smaller. With 8 trials in the family, a Sharpe ratio of +0.55 over 25 years gives a deflated Sharpe ratio of 0.236, so the family's best members are still not distinguishable from the best of 8 tries at nothing.

## What it did without, and what follows

- **Back-adjusted futures, and more of them.** The seven Yahoo series are unadjusted across rolls (#464), and seven futures from three sectors give few independent trends. Hurst et al. use 29 commodities. `databento-cme-globex` stays under `wanted` in the spec (#1039).
- **A short side.** Hurst et al. go short on a negative trend. This family's long-short trials (1 and `commodity-momentum-sixteen`) lost heavily on these series, so this unit stays long only.
- **Literature issues:** none opened. Every source that the thesis cites already has a page in `docs/literature/`.
- **For the family:** eight trials have now varied the lookback, the sort, the sizing and the volatility target on the same seven unadjusted series. The long-only trend members all land between Sharpe +0.47 and +0.55. More variations of the rule on these series add trials without new information. A further trial should change the data: back-adjusted series, or a wider set of futures.
