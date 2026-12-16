# Gold, broad commodities and base metals on three different signals, equal weights, weekly

Draw `draw-1216110535`: an explore draw for a weekly portfolio in the commodities market, with `equal` weighting suggested. This thesis is committed before any test.

## The claim

An equal-weight portfolio of three commodity strategies has a higher net Sharpe ratio over cash than each strategy alone, and a smaller maximum drawdown than each strategy alone. Each strategy holds a different part of the commodity market, and each leaves it on a different signal:

- `gold-real-yield-shock-exit` (weekly): holds `GLD`, and holds bills only while FRED's 10-year TIPS yield (`DFII10`) is more than 0.5 percentage point above its level 20 daily bars before.
- `commodity-etfs-financial-conditions` (weekly): holds `DBA`, `DBB`, `DBE`, `GLD` and `SLV`, a fifth each, while the Chicago Fed's NFCI fell over its last 4 weekly values, and holds bills when it did not.
- `dbb-danish-rate-easing` (monthly): holds `DBB`, and holds bills while Denmark's three-month interbank rate (`IR3TIB01DKM156N`) is higher than three monthly values before.

Each strategy has a third of the capital at all times (`weighting: equal`). The portfolio's horizon is weekly, the finest of its members' horizons.

## The mechanism

- **Three exits on three different signals.** Each sleeve goes to bills on its own signal: a fast rise in the real yield, a tightening of US financial conditions, and a rise in a European short rate. The three signals agree only part of the time, so the sleeves are rarely in bills together and rarely in the market together. Their book returns should have a correlation below that of their assets.
- **Three different parts of the market.** Gold is a monetary asset, and its correlation with base metals and energy is low. The broad sleeve holds agriculture, energy and metals together. Base metals follow global industrial demand. So a fall in one part, as base metals in 2008 or gold in 2013, hits only a part of the book.
- **Each sleeve's exit cuts its own worst falls.** Each sleeve alone has a smaller drawdown than its asset held (−37.8% against −45.6% for `GLD`, −44.9% against −55.7% for the five ETFs, −31.5% against −60.6% for `DBB`). The falls of the three sleeves come at different times, so their mix should fall less than each.
- **Fixed weights read no variance.** The three sleeves have volatilities of 13% to 18%, so equal weights give approximately equal risk. With three sleeves, an estimated covariance adds error and little information (DeMiguel, Garlappi and Uppal 2009).

Who loses: the holders of commodities who stay in through a real-rate shock, a credit tightening or a rise in funding rates. Those are the times when leveraged and financed holders must sell.

## The sources

- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies* 22(5), 1915–1953 (`docs/literature/optimal-versus-naive-diversification.md`). This is the reason for the fixed weights. It gives no rule for these sleeves, so the spec has no `source`, and the backtest has no split at a source's date.
- Barsky, Epstein, Lafont-Mueller and Yoo (2021), the source of the gold sleeve, in `registry/strategies/gold-real-yield-shock-exit.md`.
- The broad sleeve rests on no reviewed source (`registry/strategies/commodity-etfs-financial-conditions.md`).
- The base-metals sleeve rests on the dependency graph's edge from `IR3TIB01DKM156N` to `DBB` in the build as of 2020-01-01 (`registry/strategies/dbb-danish-rate-easing.md`).

**A selection to declare.** The draw suggested no weekly commodity strategy. I read the 43 weekly and monthly strategies in the commodities market. No portfolio holds any of these three. I chose one sleeve for each part of the market: gold, the broad basket and base metals. In each part, I chose the strategy with the best recorded verdict. So I chose on known results, and this test is not out of sample. The known results, net, on the same store: `gold-real-yield-shock-exit` is `paper trade` (Sharpe +0.59, drawdown −37.8%, from 2004-11-23), `commodity-etfs-financial-conditions` is `candidate` (Sharpe +0.36, drawdown −44.9%, from 2004-11-23), and `dbb-danish-rate-easing` is `paper trade` (Sharpe +0.44, drawdown −31.5%, from 2007-02-02). I did not choose the four `gold-dollar-trend` revisions, because they hold `GLD` and would put two gold sleeves in the book.

## What the dependency graph says

`docs/tickers/GLD.md`, section 4: the latest build has no usable edge into `GLD`. The base-metals sleeve rests on the edge from `IR3TIB01DKM156N` to `DBB` (lag of three months, negative sign) in the build as of 2020-01-01. That build saw no day after 2019-12-31, so the span from 2020 is out of sample for that sleeve. The portfolio adds no edge of its own, so the spec names no `edges`.

## The exact rule

- Holdings: `gold-real-yield-shock-exit` (`GLD`), `commodity-etfs-financial-conditions` (`DBA`, `DBB`, `DBE`, `GLD`, `SLV`) and `dbb-danish-rate-easing` (`DBB`), each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/3. There is no window.
- Horizon: weekly, the finest horizon of the three.
- Costs and tax: each sleeve's venue costs, the UK tax regime, the `DTB3` risk-free rate.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: correlations of the sleeves' daily net returns between +0.2 and +0.5, because `GLD` is in two sleeves and `DBB` in two; an annual volatility between 10% and 13%; a maximum drawdown between −25% and −35%; and a net Sharpe ratio over cash between +0.35 and +0.55. The mean of the three sleeves' Sharpe ratios is +0.46. So the portfolio beats the gold sleeve alone only if the diversification is large. I expect the verdict `candidate` or `paper trade`, and I expect the claim to fail on Sharpe against the gold sleeve and to hold on drawdown.

Refuted if the portfolio's net Sharpe ratio over cash is not higher than that of `gold-real-yield-shock-exit` alone in the same run, or if its maximum drawdown is not smaller than that of each sleeve alone.
