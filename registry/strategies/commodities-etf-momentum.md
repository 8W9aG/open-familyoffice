# Commodity sector ETF momentum, rebalanced monthly

Draw `draw-1202015352`: an explore draw for a monthly strategy in the commodities market. This thesis is committed before any test.

## The claim

At the start of each month, rank five regulated NYSE Arca commodity sector ETFs — gold (`GLD`), silver (`SLV`), base metals (`DBB`), agriculture (`DBA`), and energy (`DBE`) — on their trailing 252-day (~12-month) return. Hold long up to the top two sectors (`holdings: 2`) whose 252-day return is strictly positive, weighted inversely by their 63-day volatility and capped at 50% per ETF (`cap: 0.50`) so any unfilled slots earn three-month Treasury bills (`DTB3`). Benchmark against `1/N` of the five commodity sector ETFs bought and held.

Testing commodity momentum on physically backed bullion ETFs (`GLD`, `SLV`) and Optimum-Yield futures ETFs (`DBB`, `DBA`, `DBE`) removes the unadjusted front-month roll jumps (#464) that distorted Yahoo Finance's continuous futures in `commodity-momentum` and `commodity-momentum-long-broad`, brings UK tax cleanly into scope, and stays 100% on regulated venues.

## The mechanism

Bakshi, Gao and Rossi (2019), Miffre and Rallis (2007), and Shen, Szakmary and Sharma (2007) show that commodity momentum is a distinct factor alongside broad commodity market exposure and carry, priced by innovations in speculative demand and slow supply-inventory adjustments across physical markets. When a commodity sector enters a supply deficit (backwardation or macro demand boom), inventories deplete slowly over quarters and prices trend upward; when a sector enters oversupply (contango), roll decay and weak spot prices create multi-year drawdowns (such as energy and agriculture during 2011–2020).

Combining cross-sectional ranking (`top: 2` of 5 sectors) with an absolute-momentum gate (`return(price, 252) > 0`) concentrates capital in the strongest trending sectors while rotating into three-month Treasury bills during broad commodity bear markets. Inverse-volatility weighting prevents high-volatility silver (`SLV`) or energy (`DBE`) from dominating portfolio risk.

## The sources

- Bakshi, G., Gao, X. and Rossi, A. G. (2019). Understanding the sources of risk underlying the cross section of commodity returns. *Management Science* 65(2), 619–641. Only its abstract and summary findings were read here; a literature issue will be opened for a full review.
- Miffre, J. and Rallis, G. (2007). Momentum strategies in commodity futures markets. *Journal of Banking & Finance* 31(6), 1863–1886 (literature issue #1071).
- Shen, Q., Szakmary, A. C. and Sharma, S. C. (2007). An examination of momentum strategies in commodity futures markets. *Journal of Futures Markets* 27(3), 227–256 (literature issue #1148).
- Gorton, G. and Rouwenhorst, K. G. (2006), reviewed in `docs/literature/commodity-futures-facts.md`, and Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`.

## The exact rule

- Tickers: `GLD` (existing) plus `SLV` (iShares Silver Trust), `DBB` (Invesco DB Base Metals Fund), `DBA` (Invesco DB Agriculture Fund), and `DBE` (Invesco DB Energy Fund), registered in this PR on Yahoo Finance (`NYSE Arca`).
- Horizon: `monthly`.
- Parameters: `lookback: 252`, `vol_window: 63`, `holdings: 2`, `cap: 0.50`, `zero: 0.0`.
- Signal (`score`): `return(price, lookback)`.
- Condition (`when`): `gt(return(price, lookback), value(zero))`.
- Sizing: `weights: inverse_volatility`, `window: vol_window`, `side: long`, `top: holdings`, `cap: cap` (up to two positive-momentum commodity ETFs, max 50% each, remainder in three-month Treasury bills).
- Benchmark: the default, `1/N` of the five commodity sector ETFs bought and held.

## The result expected, and what refutes it

Expected: higher annualized net return, higher net Sharpe ratio, and substantially smaller maximum drawdown than `1/N` buy-and-hold across the five commodity ETFs (2007–2026), positive gross return spread between selected top-2 positive-momentum sectors and unselected sectors, passing UK tax and regulated venues, and trading costs well within Carver's one-third limit (because NYSE Arca ETFs trade with tighter spreads than Yahoo continuous futures).

Refuted if selected sector-months do not outperform unselected sector-months before costs, if mean excess return over `1/N` after costs and UK tax is at or below zero, if trading costs exceed a third of gross Sharpe ratio, or if the deflated Sharpe ratio fails the harness's 0.95 level.
