# Gold/silver pairs and overnight gold, equal weights, hourly

Draw `draw-1203034520`: an explore draw for an hourly portfolio in the commodities market, with `equal` weighting suggested. This thesis is committed before any test.

## In brief

- **Claim:** Gold-silver pairs reversion and overnight gold earn from different sources, so an equal-weight mix has a higher Sharpe ratio than each alone and than buy and hold.
- **Rule:** Hold `gold-silver-ratio-hourly` and `precious-metals-overnight-gld` at half of the capital each, with hourly rebalancing; idle cash earns bills.
- **Result:** Sharpe +0.72 against buy and hold's +0.67 from 2024 to 2026, with a drawdown of 9% against 57%, under decision rule version 6 (#1562); rejected.

## The claim

An equal-weight portfolio of two hourly precious-metals ETF strategies has a higher Sharpe ratio than each of the two strategies alone, and a higher Sharpe ratio than buy-and-hold of `GLD` and `SLV`:

- `gold-silver-ratio-hourly`: market-neutral pairs reversion on the `GLD`/`SLV` ratio (Gatev, Goetzmann and Rouwenhorst 2006).
- `precious-metals-overnight-gld`: long `GLD` from the 15:30 ET bar to the close of the next 09:30 ET bar (Blose, Gondhalekar and Kort 2018).

Each strategy has half of the capital at all times (`weighting: equal`). When a strategy holds cash, its half earns three-month bills.

## The mechanism

- **Two different sources of return.** The pairs rule earns a relative-value convergence between gold and silver, with almost no exposure to the direction of gold. The overnight rule earns gold's drift outside the US session, which is a directional exposure to gold. The earlier test of `commodities-hourly-minvar` measured the hourly correlation of their net returns as +0.030.
- **They seldom hold at the same time.** In that test, the pairs rule held a position on 11.4% of hourly bars and the overnight rule on 14.2%. So the portfolio's volatility is approximately the square root of the sum of the two halves' variances: approximately 10% a year, against 19.2% for the overnight rule alone.
- **Fixed weights read no variance.** In `commodities-hourly-minvar`, `shrunk_min_variance` gave 100% of the capital to whichever sleeve was open, because a sleeve in cash gets weight 0. That made the portfolio a copy of the overnight rule, with more turnover. A fixed half for each strategy can't do that (DeMiguel, Garlappi and Uppal 2009).

Who loses: holders of a single directional gold position, who take all of gold's drawdown, and allocators who scale a sparse sleeve to full notional each time it opens and pay the spread on the full notional.

## The sources

- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies* 22(5), 1915–1953 (`docs/literature/optimal-versus-naive-diversification.md`). This is the reason for the fixed weights. It does not give a rule for these sleeves, so the spec has no `source` and the backtest has no split at a source's date.
- `registry/portfolios/commodities-hourly-minvar.md`: its write-up proposed this pair with fixed weights.
- The two strategies' own sources are in `registry/strategies/gold-silver-ratio-hourly.md` and `registry/strategies/precious-metals-overnight-gld.md`.

**A selection bias to declare.** I chose these two sleeves after I saw their results on the same 2024–2026 Yahoo hourly sample: the pairs rule is `candidate` (Sharpe +1.38), and the overnight rule has Sharpe +0.87. The third sleeve of `commodities-hourly-minvar` (Sharpe −0.13) is not included. So this test is not out of sample. The portfolio's DSR counts 1 trial and does not include this selection. Read its result as a check of the combination, not as new evidence for the two sleeves.

## The exact rule

- Holdings: `gold-silver-ratio-hourly` (`GLD`, `SLV`) and `precious-metals-overnight-gld` (`GLD`), each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/2. There is no window.
- Horizon: `hourly`, the finest horizon of the two holdings.
- Venue and tax: Interactive Brokers US stocks (`ibkr-us-stocks`), UK tax regime, `DTB3` risk-free rate, seed 0. Orders of the two strategies on `GLD` net out before costs.
- Benchmarks: the harness's buy-and-hold of `GLD` and `SLV`, cash (`DTB3`), each strategy alone, and `commodities-hourly-minvar`.

## The result expected, and what refutes it

Expected: annual volatility between 8% and 12%; a net Sharpe ratio higher than +1.0 and higher than that of each strategy alone; maximum drawdown smaller than −12%; costs less than one third of the gross Sharpe ratio (`trading speed` passes); and a return above cash in each calendar year. Because the sample is short (approximately 2.9 years), DSR may fail 0.95.

Refuted if the portfolio's net Sharpe ratio is not higher than the Sharpe ratio of `gold-silver-ratio-hourly` alone (+1.38 in its earlier record), or if the net return is below cash, or if `trading speed` fails.

## The result

The test: `scripts/backtest_portfolios.py`, which runs `portfolios.evaluate_portfolio` on Yahoo Finance hourly `GLD` and `SLV` bars and FRED `DTB3`, from 2024-01-04 to 2026-12-02 (5,087 hourly periods, 2.91 years). Idle cash earns `DTB3`. Fills pay Interactive Brokers US stock commissions and the quoted spreads (1 bp on `GLD`, 2 bps on `SLV`). The portfolio runs before tax, because `gold-silver-ratio-hourly` holds short positions. The harness's benchmark is buy-and-hold of `GLD` and `SLV`.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/portfolios/commodities-hourly-pair-overnight-equal.json`) has a DSR of 0.916, against 0.973 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

**Verdict label: candidate.** The look-ahead oracle, **deflated Sharpe ratio** (**DSR 0.973** against 0.95, over 1 trial), **StepM** (it rejects zero alpha at a family-wise error of 10%), position (12.4% mean gross exposure) and regulated venues passed. **Excess after costs and tax** failed: the mean excess over buy-and-hold of `GLD` and `SLV` is **−0.000086** a period, so it isn't a paper trade. `trading speed` passed: costs took **20%** of the Sharpe ratio before costs. Warnings: short positions outside the UK tax rules, the default 0.20% a year borrow fee (#554), Yahoo survivorship (#231), no crisis windows (#557), and a lower tail exponent of 0.89 ± 0.06 (#455).

| Net, 2024-01-04 to 2026-12-02 | Total | A year | Volatility | Raw Sharpe | Sharpe over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| **`commodities-hourly-pair-overnight-equal`** | **+38.0%** | **+11.7%** | **10.1%** | **+1.14** | **+0.72** | **−9.2%** |
| `gold-silver-ratio-hourly` alone | +24.0% | +7.7% | 5.5% | +1.38 | +0.59 | −5.5% |
| `precious-metals-overnight-gld` alone | +49.5% | +14.8% | 19.3% | +0.81 | +0.59 | −21.8% |
| `commodities-hourly-minvar` (same run) | — | +13.9% | 18.7% | +0.79 | +0.56 | −18.0% |
| Buy-and-hold `GLD` + `SLV` | +84.1% | +23.3% | 33.4% | +0.80 | +0.67 | −56.7% |
| Cash (`DTB3`) | +13.5% | +4.4% | 0.3% | — | — | 0.0% |

By calendar year:

| Year | Portfolio | Pairs alone | Overnight alone | Buy-and-hold | Cash |
| --- | --- | --- | --- | --- | --- |
| 2024 | +12.2% | +6.1% | +18.2% | +26.3% | +5.1% |
| 2025 | +19.7% | +4.5% | +35.9% | +103.9% | +4.2% |
| 2026 (to 2 December) | +2.8% | +11.8% | −6.9% | −28.5% | +3.6% |

The two sleeves' hourly net returns have a correlation of +0.029. Each has a fixed weight of 0.5. The overnight sleeve gives 68% of the portfolio's mean return and 92% of its risk; the pairs sleeve gives 32% of the return and 8% of the risk.

**Did the thesis hold? No, on the test that it set itself.** The refutation was "a net Sharpe ratio not higher than that of `gold-silver-ratio-hourly` alone (+1.38)". The portfolio's raw net Sharpe ratio is +1.14, which is lower. The other expectations held, except one:

- Held: volatility 10.1% (expected 8% to 12%); maximum drawdown −9.2% (expected smaller than −12%); `trading speed` passed (20%); the net return (+11.7% a year) is above cash.
- Held, against the expectation: DSR passed (0.973), and StepM passed.
- Did not hold: the return was below cash in 2026 (+2.8% against +3.6%), because the overnight sleeve lost 6.9% in the 2026 fall of gold.
- The Sharpe ratio over cash is +0.72, higher than each sleeve alone (+0.59 each) and higher than `commodities-hourly-minvar` (+0.56). The raw Sharpe ratio counts the bills that the pairs sleeve earns while it is idle as return, which makes the pairs sleeve look better alone than the excess Sharpe ratio does. I wrote the refutation with the raw figure, so the thesis is refuted. I record the excess result here, but it is not evidence for the thesis, because I chose that measure only after I saw the result.

Against `commodities-hourly-minvar`, the fixed weights did what the mechanism said: they halved volatility (10.1% against 18.7%), halved the drawdown, cut turnover from 36.7% to 16.0%, and lifted DSR from 0.908 to 0.973. There is no `source` in the spec, so the harness has no `after the source` check.

## What it did without

- **A long hourly record (`wanted: polygon-us-etf-intraday`).** Yahoo keeps only approximately 730 days of hourly bars, so the sample is 2.91 years of a gold bull market and its 2026 fall. It covers no crisis window (#557) and no long precious-metals bear market.
- **An out-of-sample choice of sleeves.** I chose the two sleeves after I saw their results on this same sample. The portfolio's DSR counts 1 trial and does not include that choice, so its DSR 0.973 is too high. Only data after 2026-12-02, or the earlier years that Polygon would give, can test the pair without this bias.

## Literature issues opened

None. DeMiguel, Garlappi and Uppal (2009) is in `docs/literature/optimal-versus-naive-diversification.md`, and the two sleeves' sources are tracked in their own write-ups.
