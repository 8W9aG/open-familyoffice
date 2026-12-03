# Gold/silver pairs and overnight gold, equal weights, hourly

Draw `draw-1203034520`: an explore draw for an hourly portfolio in the commodities market, with `equal` weighting suggested. This thesis is committed before any test.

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
