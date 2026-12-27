# Quarterly inverse-volatility risk parity across six commodity ETFs

Draw `draw-1215012056`: an explore draw for a quarterly strategy in the commodities market. This thesis was written and committed before any test.

## In brief

- **Claim:** Weighting six US commodity ETFs inversely by trailing one-year volatility beats equal-weighted benchmarks over the next quarter.
- **Rule:** At the start of each quarter, hold every ready fund of DBA, DBB, DBE, USO, SLV and GLD long in shares proportional to inverse 252-day volatility.
- **Result:** Sharpe +0.30 against the benchmark's +0.21 from 2006 to 2026, with a drawdown of 55% against 63%; rejected.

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

## The result

The test: `uv run python scripts/backtest.py commodity-etf-risk-parity-quarterly`, 1 trial, on Yahoo Finance's daily bars of `DBA`, `DBB`, `DBE`, `USO`, `SLV` and `GLD` from `2006-01-04` to `2026-12-11` (`5,268` trading days), rebalanced at the start of each quarter. Each fund enters once it has 253 daily closes, so the book begins in 2006 with `GLD` and adds `USO`, `SLV`, `DBA`, `DBB` and `DBE` as their trailing windows fill. Idle cash earns `DTB3`, and fills pay IBKR US stock fees, quoted spreads on `GLD` (1 bp) and `SLV` (2 bp) from 2024-01-01 and range-based spread estimates elsewhere. The returns are before UK tax.

**Verdict label: `rejected`.** The strategy passed the look-ahead oracle, StepM (rejecting zero alpha at 10% family-wise error), position exposure (100.00% mean gross exposure) and the `excess after costs and tax` check (its Sharpe ratio over bills beat the quarterly-reset benchmark by `+0.001151` a period, though its arithmetic mean excess over that benchmark was `−0.000003` a period). It failed the deflated Sharpe ratio gate: **DSR `0.916` against the `0.95` threshold over 1 trial**, and therefore also failed the pool-candidate check (`in-market PSR 0.916 vs 0.95`, `null p = 0.001`, `in-market return +0.020%`).

| Metric | Strategy, net | Buy and hold (quarterly reset) | 1/N |
| --- | --- | --- | --- |
| Total return | +207.7% | +133.2% | — |
| Return a year | +5.5% | +4.1% | +2.2% |
| Volatility | 16.9% | 18.7% | — |
| Sharpe ratio | +0.30 | +0.22 | +0.12 |
| Sortino ratio | +0.42 | +0.30 | — |
| Max drawdown | −54.8% | −63.1% | −71.2% |
| Beta to benchmark | 0.88 | 1.00 | — |
| Mean gross exposure | 100.0% | 100.0% | 100.0% |

Turnover was very low (`0.19%` a day, roughly 49% a year), and trading costs took only 2% of the gross Sharpe ratio (cumulative cost drag `0.0496`). Equity market beta was `0.31` (`0.37` in down markets, `0.24` in up markets), and FF5 + momentum alpha was `+2.36% ± 3.42%` a year (`R² = 0.133`). Against the market competitor `GLD`, mean excess was `−0.000215` a period: diluting gold with energy, agriculture, base metals and silver lagged holding gold alone.

**The `after the source` check.** Split at the sample end of Maillard, Roncalli and Teïletche (2010), `2008-03-31`:

| Span | Periods | Strategy Sharpe | Benchmark Sharpe | Mean excess a period |
| --- | --- | --- | --- | --- |
| 2006-01 to 2008-03 | 562 | +1.30 | +0.92 | +0.032% (+0.000317) |
| 2008-04 to 2026-12 | 4,706 | +0.27 | +0.23 | +0.001% (+0.000006) |

The `after the source` check **passed**: over the 4,706 trading days after March 2008, the strategy kept a positive mean excess (`+0.001%` a period) and a higher Sharpe ratio (`+0.27` against `+0.23`).

**Whether the thesis held.** Directionally, every claim in the thesis held: inverse-volatility weighting beat both equal-weighted buy-and-hold and 1/N on Sharpe ratio (`+0.30` vs `+0.22` and `+0.12`), raised compound annual return (`+5.5%` vs `+4.1%` and `+2.2%`), lowered annualised volatility (`16.9%` vs `18.7%`) and cut maximum drawdown (`−54.8%` vs `−63.1%` and `−71.2%`), while staying ahead of the benchmark after `2008-03-31`. None of the stated refutation conditions triggered.

Yet the harness **rejected** the unit because a Sharpe ratio of `+0.30` over 21 years (`DSR = 0.916`) is not reliably distinct from zero at the 95% confidence level, even for a single untuned trial. Part of the full-sample gap also comes from the pre-2008 stagger (`benchmark tickers` warning): because `GLD` listed before the other five funds, inverse-volatility weighting entered the later, more volatile funds only after their 253-day warm-up, yielding a wide early spread (`+1.30` vs `+0.92`). Once all six funds were active from April 2008 onward, the Sharpe improvement narrowed to `+0.04` (`+0.27` vs `+0.23`), and the lower tail remained heavy (lower tail exponent `2.55 ± 0.16`). Rebalancing a long-only commodity basket by inverse volatility genuinely dampens variance drag from `USO` and `SLV`, but cannot overcome the modest unconditional Sharpe ratio of broad commodity ETFs or beat `GLD` alone.

## What it did without

- **Full covariance Equal Risk Contribution.** The spec uses the equal-correlation closed form ($w_i \propto 1/\sigma_i$) rather than solving Maillard, Roncalli and Teïletche's full covariance ERC problem. Because `GLD` and `SLV` correlate tightly, and `DBE` and `USO` both hold crude oil, pairwise correlations across the six funds are unequal and inverse-volatility weighting double-counts energy and precious metals relative to true ERC.
- **Individual commodity futures with stated rolls.** Six ETFs compress 25+ distinct commodity markets into six funds, and `USO` carries heavy front-month contango drag that a diversified futures curve avoids.
- **Historical quoted spreads.** Only `GLD` and `SLV` have quoted spreads (from 2024-01-01); earlier bars and the other four funds rely on range-based spread estimates, though quarterly turnover is low enough that costs consumed only 2% of gross Sharpe.
- **Unlevered exposure.** Unlike Asness, Frazzini and Pedersen (2012), the book is capped at 100% gross exposure with no leverage or volatility targeting.

## Datasets wanted

Recorded under `wanted` in `registry/strategies/commodity-etf-risk-parity-quarterly.yaml`:

- **`norgate-futures`** (Norgate Data, paid, about USD 270 a year, impact `high`): back-adjusted continuous commodity futures across 25+ contracts with stated roll schedules from the 1970s, replacing six sector ETFs and front-month contango drag in `USO`.
- **`etf-quoted-spreads`** (NYSE Arca / TAQ, paid, impact `low`): historical daily quoted bid-ask spreads for `DBA`, `DBB`, `DBE`, `USO`, `SLV` and `GLD` back to each fund's listing date.

## Literature issues

None opened. All three cited sources are already reviewed in `docs/literature/`: Maillard, Roncalli and Teïletche (2010) in `docs/literature/equal-risk-contribution.md`, Asness, Frazzini and Pedersen (2012) in `docs/literature/leverage-aversion-risk-parity.md`, and Gorton and Rouwenhorst (2006) in `docs/literature/commodity-futures-facts.md`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.45% | +5.46% |
| Sharpe ratio, net | +0.298 | +0.299 |
| Maximum drawdown | -54.8% | -54.8% |
| Costs, of capital | 5.2% | 4.5% |
| Deflated Sharpe ratio | 0.914 | 0.914 |

The verdict does not change.
