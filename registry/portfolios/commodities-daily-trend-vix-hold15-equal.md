# Commodity trend filter and gold held 15 days after VIX spikes, equal weights

Draw `draw-1209004841`: a revise draw for `commodities-daily-tsmom-vix-equal`, a daily-horizon draw in the commodities market. This thesis was committed before any test.

`commodities-daily-tsmom-vix-equal` was rejected, with a Sharpe ratio over cash of +0.06. It is itself a revision of `commodities-daily-trend-vix-equal` (+0.12, rejected). Two things failed in it:

- **Its monthly sleeve did not trade monthly.** A portfolio acts at the finest horizon of its sleeves and asks each sleeve for its targets each time (#2068, open). So the monthly trend rule was rebalanced each day, and costs took 51% of the Sharpe ratio before costs.
- **Its VIX sleeve earned less than bills.** `gold-vix-safe-haven` trades each time the VIX z-score crosses 1. Alone, it has a Sharpe ratio over cash of −0.03, and costs take 58% of its Sharpe ratio before costs. Neither portfolio changed it.

This revision answers both. Each of its sleeves has a daily horizon of its own, so #2068 can't change how it trades. And its VIX sleeve is `gold-vix-safe-haven-hold15`, which holds gold for 15 days after a spike and trades much less.

## The claim

An equal-weight portfolio of `commodity-etf-trend-filter` and `gold-vix-safe-haven-hold15` has a higher net Sharpe ratio over cash than both earlier portfolios of this family, because its VIX sleeve pays much less in costs and holds gold through the whole safe-haven window.

## The mechanism

- **The hedge trades less.** The first VIX rule sells gold when the z-score falls below 1, and buys again when it rises. The 15-day hold keeps the position through those crossings. In the sleeves' own records, turnover is 1.8% of the book a day against 5.1%, and costs take 17% of the Sharpe ratio before costs against 58%.
- **The hedge lasts as long as the effect.** Baur and Lucey (2010) find that gold is a safe haven for about 15 trading days after equity stress. The first rule often leaves before that.
- **The trend filter needs the hedge in sharp reversals.** Faber's filter waits for a price to cross its 210-day mean, so it loses in a sudden fall. In `commodities-daily-trend-vix-equal`, the VIX sleeve earned in 2008, 2011, 2018 and 2023, when the trend filter lost.
- **Fixed weights read no variance.** The VIX sleeve is in bills about two thirds of the time, so a windowed weighting could give it weight 0 or nearly all of the capital. Equal fixed halves can't do that (DeMiguel, Garlappi and Uppal 2009).

Who loses: investors who sell gold too early after a stress, and those who hold commodities through long declines. The lower costs take no edge from anyone: the portfolio only pays less to market makers.

**What works against it.** The 15-day hold is in `GLD` 34% of the time, against 11% for the first rule. The trend filter also holds `GLD` while gold's trend is up. So the two sleeves overlap more, and should diversify each other less.

## The sources

- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies* 22(5), 1915–1953 (`docs/literature/optimal-versus-naive-diversification.md`). The reason for the fixed weights. It gives no rule for these sleeves, and a portfolio's spec has no `source`, so the backtest has no split at a source's date.
- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? The source of the VIX sleeve, in `registry/strategies/gold-vix-safe-haven-hold15.md` (#1079).
- Faber, M. (2007). A quantitative approach to tactical asset allocation. The source of the trend sleeve, in `registry/strategies/commodity-etf-trend-filter.md` (#1185).
- The records of `commodities-daily-trend-vix-equal` and `commodities-daily-tsmom-vix-equal`, and their write-ups.

**A selection to declare.** I chose both sleeves with their results known on this same sample. In their own records to 2026-12-03, `commodity-etf-trend-filter` has a Sharpe ratio over cash of +0.25 and `gold-vix-safe-haven-hold15` of +0.12. Before I chose, I read the records of the seven daily strategies in the registry that hold only commodities. These two have the highest Sharpe ratios of the seven. So this test is not out of sample. It is also the third portfolio of its line, and the harness judges each portfolio as one trial, so its DSR is too generous.

## The exact rule

- Holdings: `commodity-etf-trend-filter` (each day, long each of `DBA`, `DBB`, `DBE`, `GLD` and `SLV` whose close passes Faber's 210-day filter, the rest in bills) and `gold-vix-safe-haven-hold15` (each day, long `GLD` when the z-score of FRED `VIXCLS` over 252 days was above 1 on at least one of its last 15 values, otherwise bills), each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/2. There is no window.
- Horizon: daily, the horizon of both holdings.
- Venue and tax: Interactive Brokers US stocks (`ibkr-us-stocks`), UK tax regime, `DTB3` risk-free rate. Orders of the two sleeves on `GLD` net out before costs.
- Benchmarks: the harness's benchmarks of the five tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: a net Sharpe ratio over cash between +0.15 and +0.25; costs below a third of the Sharpe ratio before costs, so `trading speed` passes; annual volatility between 8% and 11%; a correlation of the two sleeves between +0.3 and +0.6; and a maximum drawdown between −25% and −40%. The verdict will be `rejected`: the portfolio holds much less gold than its benchmark in a sample where gold rose strongly, so the mean excess over the benchmark should be below 0.

Refuted if the net Sharpe ratio over cash is not above +0.12, the better of the two earlier portfolios, or if costs take a third or more of the Sharpe ratio before costs. If it is above +0.12 but not above the trend filter alone on the same days, the cheaper hedge helps the portfolio, but the hedge is still not worth its half of the capital.
