# Quarterly inverse-volatility risk parity across six commodity ETFs

Draw `draw-1215012056`: an explore draw for a quarterly strategy in the commodities market. This thesis was written and committed before any test.

## The claim

Among the six registered US-listed commodity exchange-traded funds (`DBA`, `DBB`, `DBE`, `USO`, `SLV` and `GLD`), holding every ready fund long only at the start of each quarter in shares proportional to the inverse of its trailing one-year daily return volatility earns a higher Sharpe ratio, lower volatility and a positive mean excess return over equal-weighted buy-and-hold and 1/N of the same six funds after costs, and holds out of sample after the primary source's sample end (`2008-03-31`).

## The mechanism

Commodity sectors differ sharply in realised volatility and roll mechanics. Gold (`GLD`) and diversified agriculture (`DBA`) usually run at much lower daily volatility than silver (`SLV`) or front-month crude oil (`USO`), and `USO` additionally absorbs steep front-month contango drag during oil gluts while `GLD` and `SLV` hold allocated bullion with no futures roll (`docs/tickers/GLD.md`). Under equal-weighted 1/N or passive buy-and-hold, the two most volatile funds dominate portfolio variance and drawdowns even though they carry only a third of the capital.

Two mechanisms predict that inverse-volatility risk parity improves on equal weights:

- **Equal risk contribution.** Maillard, Roncalli and Teïletche (2010) prove that when pairwise correlations across assets are equal, the Equal Risk Contribution (ERC) portfolio reduces in closed form to inverse-volatility weighting ($w_i \propto 1 / \sigma_i$), with volatility strictly bounded between the minimum-variance portfolio and 1/N. Weighting by $1 / \sigma_i$ removes the covariance estimation error and higher turnover of minimum-variance optimisation while preventing volatile sectors from dominating portfolio risk. In their commodity test (Table 4), ERC raised the Sharpe ratio over 1/N while turning over less than 2% a month.
- **Leverage aversion and speculative crowding.** Asness, Frazzini and Pedersen (2012) argue that investors who cannot or will not use leverage buy higher-volatility assets to seek higher expected returns, bidding up their prices and lowering their risk-adjusted return relative to calmer assets. In US-listed commodity funds, speculative retail and tactical flows disproportionately crowd into high-volatility single-commodity vehicles such as `USO` and `SLV` for upside convexity. The counterparties who lose are investors who hold equal-dollar or overweight allocations to high-volatility commodity funds without adjusting for risk or roll drag.

Prior commodity ETF units in the registry (`commodity-etf-low-volatility` and `commodity-etf-relative-volatility`) tested market-neutral long-short sorts on volatility across these six funds and lost the long commodity risk premium (`beta` of −0.33 to the benchmark in `commodity-etf-low-volatility`). This unit instead stays 100% invested long across every ready fund, testing cross-sectional risk-parity weighting against passive equal weights rather than shorting volatile sectors.

## The sources

- **Main source:** Sébastien Maillard, Thierry Roncalli and Jérôme Teïletche, "The Properties of Equally Weighted Risk Contribution Portfolios", *The Journal of Portfolio Management* 36(4), 2010, pp. 60–70 (working paper May 2009), reviewed in `docs/literature/equal-risk-contribution.md`. Its commodity backtest (Table 4) covers eight agricultural commodities from 1979 through March 2008 using a one-year window of daily returns and monthly rebalancing, reporting a gross Sharpe ratio of 0.49 for ERC against 0.27 for 1/N and monthly turnover of 1.86%. **Sample end: `2008-03-31`. Published: `2010`.** The source's own backtest is not evidence here; only the harness's result is.
- **Supporting sources:**
  - Clifford S. Asness, Andrea Frazzini and Lasse H. Pedersen, "Leverage Aversion and Risk Parity", *Financial Analysts Journal* 68(1), January/February 2012, pp. 47–59, reviewed in `docs/literature/leverage-aversion-risk-parity.md`, which defines simple risk parity as $1 / \sigma$ weights with no covariance inversion (samples end June 2010, published 2012).
  - Gary Gorton and K. Geert Rouwenhorst, "Facts and fantasies about commodity futures", *Financial Analysts Journal* 62(2), 2006, pp. 47–68, reviewed in `docs/literature/commodity-futures-facts.md`, documenting long-run commodity risk premia and noting that commodity ETFs are the tradable stand-in whose returns already embed fund fees and roll yields.
- **What this rule changes.** Maillard, Roncalli and Teïletche solve full numerical ERC monthly on eight agricultural commodities. This rule uses the equal-correlation closed form ($w_i \propto 1 / \sigma_i$), rebalances quarterly (matching the draw's horizon), and spans all six registered US commodity ETFs across agriculture, base metals, diversified energy, front-month crude oil, silver and gold.

## What the dependency graph says

All six funds (`DBA`, `DBB`, `DBE`, `USO`, `SLV`, `GLD`) are members of the dependency graph's latest build (`registry/graphs/all.json`, as of 2026-12-08). Among the six, only `GLD` has a ticker research report (`docs/tickers/GLD.md`); its section 4 reports that the latest build has no usable edge into `GLD`. In the `all-2020-01-01` build (`registry/graphs/suggested-edges.json`), the usable Granger edges targeting these funds are:

- `fred/CP0000EZ19M086NEST` into `DBE` (lag 5, sign −1, monthly), `USO` (lag 5, sign −1, monthly) and `GLD` (lag 1, sign −1, monthly);
- `fred/IR3TIB01DKM156N` into `DBB` (lag 3, sign −1, monthly);
- `yahoo-finance/EZA` into `DBB` (lag 1, sign +1, daily);
- `yahoo-finance/EEM`, `yahoo-finance/NQ=F` and `yahoo-finance/QQQ` into `SLV` (lag 1, sign +1, daily);
- none into `DBA`.

Those edges are directional macro and equity-to-commodity lead-lag hypotheses. This thesis tests cross-sectional volatility-based risk allocation inside a fully invested commodity basket and uses none of those edges; the spec sets no `edges`.

## The exact rule

- **Universe (`tickers`):** `DBA`, `DBB`, `DBE`, `USO`, `SLV` and `GLD` on `yahoo-finance` (daily bars). This includes all five of the draw's suggested tickers (`DBA`, `DBE`, `USO`, `DBB`, `SLV`) together with physical gold (`GLD`), covering every registered tradable commodity ETF.
- **Horizon:** `quarterly` (rebalanced at the start of each calendar quarter).
- **Parameters:** `window: 252` (one trading year of daily simple returns, taken directly from Maillard, Roncalli and Teïletche's one-year daily window; no other window is searched).
- **Rule:** `score: price`, `sizing: {weights: inverse_volatility, side: long, window: window}`. At the start of each quarter, hold every fund with at least 253 daily closes long only, with weight proportional to $1 / \sigma_i$, where $\sigma_i$ is the standard deviation of its last 252 daily returns, normalised so weights sum to 1 (unlevered, gross exposure 1, no short leg). Funds enter the book as they list and accumulate 253 daily closes.
- **Benchmark:** omitted, so the harness compares against equal-weighted buy-and-hold (and quarterly 1/N) of the six funds as they list.
- **Costs and tax:** IBKR US stock fees (`ibkr-us-stocks`), quoted spreads where registered (`GLD` 1 bp and `SLV` 2 bp from 2024-01-01) and range-based spread estimates elsewhere, plus the harness's default tax model.

## The result expected, and what refutes it

- **Expected:** a net Sharpe ratio above both equal-weighted buy-and-hold and 1/N of the six funds after costs, lower annualised volatility and smaller maximum drawdown than buy-and-hold, and a positive mean excess return over the benchmark both over the full sample and after `2008-03-31` (the main source's sample end).
- **Refuted:** a net Sharpe ratio at or below the equal-weighted benchmark's over the full sample, or a mean excess return over the benchmark at or below zero after `2008-03-31`.
