# Shrunk minimum-variance hourly precious-metals ETF portfolio

Draw `draw-1202132627`: an explore draw for an hourly portfolio in the commodities market (the first hourly-rebalanced commodities portfolio in the registry). This thesis is committed before any test.

## The claim

Combine one latest-revision representative from each of the registry's three distinct hourly precious-metals ETF strategy families — `gold-silver-ratio-hourly` (cross-metal pairs mean reversion on `GLD` and `SLV`), `precious-metals-overnight-gld` (overnight session hold in `GLD` from `15:30` ET to `09:30` ET), and `commodity-etf-intraday-momentum-rod` (long-only rest-of-day intraday momentum on `GLD` and `SLV` during the closing half-hour) — using **Ledoit–Wolf shrunk minimum-variance weighting** (`weighting: shrunk_min_variance`, trailing `window: 140` hourly bars, approximately one trading month) with zero mean-return estimation.

Combining these three hourly mechanisms on the same two liquid NYSE Arca ETFs (`GLD` with 1 bp spread, `SLV` with 2 bps spread) tests two distinct portfolio-construction hypotheses:

- **Signal diversification and trade netting:** Joining market-neutral `GLD`/`SLV` pairs reversion (`candidate`, Sharpe +1.38, volatility 5.5%) with directional overnight `GLD` drift (Sharpe +0.87, volatility 19.2%) and closing-half-hour rest-of-day momentum (Sharpe −0.13, volatility 2.4%) combines low-correlated return streams while netting opposing or continuous `GLD` orders at the `16:00` ET close before IBKR fees and spreads.
- **Shrunk minimum-variance allocation across heterogeneous-volatility intraday sleeves:** Ledoit and Wolf (2004) constant-correlation shrinkage regularizes the 3×3 sample covariance matrix over a trailing 140-bar window without estimating mean returns. We explicitly test whether minimum-variance weighting improves net risk-adjusted return over naive `1/N` of the same three strategies — or whether minimum-variance weighting over-allocates to the sparse, ultra-low-volatility intraday momentum sleeve (`commodity-etf-intraday-momentum-rod`, active only one bar per day at 2.4% annualized volatility) at the expense of the two higher-Sharpe sleeves.

## The mechanism

All three holdings share the exact same `hourly` cadence (`finest(["hourly", "hourly", "hourly"]) = "hourly"`) and NYSE Arca equity-ETF trading hours (`09:30–16:00` ET, seven hourly bars per trading day) on `GLD` and `SLV`, avoiding cross-frequency turnover mismatches:

- **Three distinct return drivers:**
  - `gold-silver-ratio-hourly` (Gatev, Goetzmann & Rouwenhorst 2006) takes market-neutral long/short positions whenever the 140-bar `GLD`/`SLV` ratio z-score exceeds ±2, earning relative-value convergence with near-zero directional beta to gold.
  - `precious-metals-overnight-gld` (Blose, Gondhalekar & Kort 2018) holds `GLD` only from the `15:30` ET closing bar through the overnight session and `09:30` ET opening bar, capturing non-US trading session gold drift.
  - `commodity-etf-intraday-momentum-rod` (Baltussen, Da, Lammers & Martens 2021) holds `GLD` and/or `SLV` during the `15:30–16:00` ET closing half-hour when cumulative rest-of-day returns are positive. On days when `GLD` rises intraday, its `15:30` ET entry hands off seamlessly to `precious-metals-overnight-gld`'s `16:00` ET overnight hold, netting out the closing sell-and-rebuy round trip.
- **Covariance shrinkage without mean estimation:** DeMiguel, Garlappi and Uppal (2009) show that expected-return estimation errors typically swamp mean-variance optimization out of sample. Ledoit and Wolf (2004) shrink the sample covariance matrix toward the constant-correlation target so long-only minimum-variance weights remain stable across rolling 140-bar windows. Because `shrunk_min_variance` relies strictly on realized trailing book returns, dormant sleeves with zero trailing variance receive zero weight rather than diluting capital.

Those who lose to a netted, risk-weighted multi-strategy portfolio relative to standalone sleeves or static `1/N` are allocators who pay unnetted spreads across overlapping intraday trades or concentrate risk in a single high-volatility directional sleeve.

## The sources

- Ledoit, O. and Wolf, M. (2004). Honey, I shrunk the sample covariance matrix. *Journal of Portfolio Management* 30(4), 110–119 (reviewed in `docs/literature/honey-shrunk-covariance.md`).
- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies* 22(5), 1915–1953 (reviewed in `docs/literature/`).
- `gold-silver-ratio-hourly` (Gatev, Goetzmann & Rouwenhorst 2006), `precious-metals-overnight-gld` (Blose, Gondhalekar & Kort 2018), and `commodity-etf-intraday-momentum-rod` (Baltussen, Da, Lammers & Martens 2021) — this registry.
- The trailing 140-bar window (~20 US trading days / one month) matches `gold-silver-ratio-hourly`'s lookback window and is fixed before testing.

## The exact rule

- Holdings:
  - `gold-silver-ratio-hourly` (`hourly`, `GLD` and `SLV`)
  - `precious-metals-overnight-gld` (`hourly`, `GLD`)
  - `commodity-etf-intraday-momentum-rod` (`hourly`, `GLD` and `SLV`)
- Weighting: `weighting: shrunk_min_variance`, `window: 140` (strictly ex-ante Ledoit–Wolf constant-correlation shrunk minimum-variance weights fit on the trailing 140 hourly bars of each sleeve's book returns).
- Horizon: `hourly` (`finest` across the three hourly holdings).
- Venue and tax: Interactive Brokers US Stocks (`ibkr-us-stocks`), UK tax regime (note `gold-silver-ratio-hourly` holds short positions, so the portfolio runs before tax), `DTB3` risk-free rate, seed `0`.
- Benchmarks: the harness's default union-of-tickers buy-and-hold (`GLD` and `SLV` over Yahoo's ~730-day hourly history), plus direct comparison against `1/N` equal-weight of the same three strategies, `cash` (`DTB3`), and each standalone sleeve.

## The result expected, and what refutes it

Expected: low annualized portfolio volatility well below both `precious-metals-overnight-gld` (19.2%) and `GLD`/`SLV` buy-and-hold; lower gross trading costs than the unnetted sum of the three sleeves thanks to `16:00` ET trade netting; positive net return after IBKR costs; and a clean diagnostic comparing `shrunk_min_variance` against naive `1/N` across the three sleeves (testing whether minimum-variance diversification lifts Sharpe ratio above `1/N` or suffers from over-allocating into the low-volatility, sparse `commodity-etf-intraday-momentum-rod` sleeve). Because `GLD` and `SLV` rallied strongly over 2024–2026 while the portfolio's sleeves spend most hours in cash or market-neutral pairs, we expect the portfolio to trail passive `GLD`/`SLV` buy-and-hold on raw total return while delivering far lower volatility and drawdown.

Refuted if `commodities-hourly-minvar` fails to beat `1/N` of the same three strategies on net Sharpe ratio or excess Sharpe ratio over cash, if net return falls below three-month Treasury bills (`DTB3`), if DSR fails 0.95 or StepM fails to reject zero alpha, if `trading speed` fails Carver's one-third cost limit, or if `shrunk_min_variance` concentrates capital heavily into the negative-Sharpe `commodity-etf-intraday-momentum-rod` sleeve purely because of its low time-in-market volatility.
