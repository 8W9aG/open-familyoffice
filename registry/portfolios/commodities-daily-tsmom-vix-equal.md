# Monthly commodity trend and gold on VIX spikes, equal weights

Draw `draw-1205005133`: a revise draw for `commodities-daily-trend-vix-equal`, a daily-horizon draw in the commodities market. This thesis is committed before any test.

`commodities-daily-trend-vix-equal` was rejected, and its thesis did not hold. Its Sharpe ratio over cash was +0.12, lower than the +0.25 of its trend sleeve alone. Its write-up gives two causes. First, costs took 49% of its Sharpe ratio before costs: its trend sleeve, `commodity-etf-trend-filter`, checks Faber's filter each day, so it trades each time a price crosses its 210-day mean. Second, the VIX sleeve gave 47% of the risk for 28% of the return. The write-up proposed the change that this revision makes: "A portfolio with a monthly trend sleeve would act at the daily horizon of the VIX sleeve but trade much less."

This revision changes one thing: the trend sleeve. It replaces `commodity-etf-trend-filter` with `time-series-momentum-long-commodities`, a trend rule on the same five ETFs that acts once a month. It keeps `gold-vix-safe-haven` and the equal weights.

## The claim

An equal-weight portfolio of `time-series-momentum-long-commodities` and `gold-vix-safe-haven` has a higher net Sharpe ratio over cash than `commodities-daily-trend-vix-equal`, because its trend sleeve pays much less in costs for about the same Sharpe ratio.

## The mechanism

- **The same trend, traded less.** Both trend sleeves hold `DBA`, `DBB`, `DBE`, `GLD` and `SLV` long while their trend is up, and bills while it is down. In their own records, both have a Sharpe ratio over cash of about +0.25 a year. But costs take 40% of the daily filter's Sharpe ratio before costs, and 10% of the monthly rule's. The monthly rule turns over 0.8% of its book a day on average, against 3.1% for the daily filter. So the portfolio keeps the trend and pays less for it.
- **The hedge stays.** The VIX sleeve holds `GLD` in equity stress (Baur and Lucey 2010). In the parent run it earned in 2008, 2011, 2018 and 2023, when the daily trend filter lost. A monthly trend rule reacts more slowly to a reversal than a daily one, so it should lose more in a sharp fall, and the hedge has more to do.
- **Fixed weights read no variance.** The VIX sleeve is in bills about 89% of the time, so a windowed weighting would give it weight 0 or nearly all of the capital. Equal fixed halves can't do that (DeMiguel, Garlappi and Uppal 2009).

Who loses: as in the parent, holders of a commodity book that is not hedged against a sudden fall, and holders of gold through slow declines with no stress. The change itself takes no edge from anyone: it only pays less to market makers.

## The sources

- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies* 22(5), 1915–1953 (`docs/literature/optimal-versus-naive-diversification.md`). The reason for the fixed weights. It gives no rule for these sleeves, so the spec has no `source`, and the backtest has no split at a source's date.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. The source of the new trend sleeve, in `registry/strategies/time-series-momentum-long-commodities.md`.
- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? The source of the VIX sleeve, in `registry/strategies/gold-vix-safe-haven.md`.
- `commodities-daily-trend-vix-equal`'s run, from 2004-11-19 to 2026-12-02: Sharpe ratio over cash +0.12, raw +0.35, drawdown −29.5%, costs 49% of the Sharpe ratio before costs.

**A selection to declare.** I chose the new trend sleeve with its result known: in its own record, a Sharpe ratio over cash of +0.26 from 2005 to 2026, a drawdown of 38%, and costs of 10% of its Sharpe ratio before costs (rejected). It is one of several monthly rules on these five ETFs in the registry. I chose it because it is the closest to Faber's filter: a long-only rule per ticker, with bills when the trend is down. `commodities-etf-momentum` ranks the five and holds two, and `commodities-breakeven-trend` reads inflation, not prices. So this test is not out of sample.

## The exact rule

- Holdings: `time-series-momentum-long-commodities` (at each month's start, long each of `GLD`, `SLV`, `DBA`, `DBB` and `DBE` whose 252-weekday return is above 0, weighted by 1/σ over 63 bars, capped at 25% each, the rest in bills) and `gold-vix-safe-haven` (each day, long `GLD` while the z-score of FRED `VIXCLS` over 252 days is above 1, otherwise bills), each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/2. There is no window.
- Horizon: daily, the finest horizon of the two holdings.
- Venue and tax: Interactive Brokers US stocks (`ibkr-us-stocks`), UK tax regime, `DTB3` risk-free rate. Orders of the two sleeves on `GLD` net out before costs.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: a net Sharpe ratio over cash between +0.15 and +0.25, above the parent's +0.12; costs below a third of the Sharpe ratio before costs, so `trading speed` may pass (the VIX sleeve alone still pays 58%, so it may not); annual volatility between 6% and 9%; and a maximum drawdown between −20% and −35%. The VIX sleeve's share of the risk stays near half, because this revision does not change it. The verdict will be `rejected`: the DSR is unlikely to pass with a mean excess this small.

Refuted if the portfolio's net Sharpe ratio over cash is not above +0.12, the parent's, or if costs do not take a smaller share of the Sharpe ratio before costs than the parent's 49%.
