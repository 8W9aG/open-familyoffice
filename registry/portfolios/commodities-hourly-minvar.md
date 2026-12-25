# Shrunk minimum-variance hourly precious-metals ETF portfolio

Draw `draw-1202132627`: an explore draw for an hourly portfolio in the commodities market (the first hourly-rebalanced commodities portfolio in the registry). This thesis is committed before any test.

## In brief

- **Claim:** Three hourly gold and silver ETF strategies, weighted by shrunk minimum variance, earn a higher Sharpe ratio than buy and hold of `GLD` and `SLV`.
- **Rule:** Hold `gold-silver-ratio-hourly`, `precious-metals-overnight-gld` and `commodity-etf-intraday-momentum-rod`, with Ledoit-Wolf shrunk minimum-variance weights over 140 hourly bars.
- **Result:** Sharpe -14.43 against buy and hold's +0.39 from 2004 to 2026, with a drawdown of 100% against 58%; rejected.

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

## The result

The test: `portfolios.evaluate_portfolio` on `commodities-hourly-minvar` (`weighting: shrunk_min_variance`, `window: 140` hourly bars, combining `gold-silver-ratio-hourly`, `precious-metals-overnight-gld`, and `commodity-etf-intraday-momentum-rod`), using Yahoo Finance hourly `GLD` and `SLV` bars and FRED `DTB3` from 2024-01-04 to 2026-12-01 (5,071 hourly periods, 2.91 years). Idle cash earns FRED's three-month bill rate (`DTB3`), fills pay Interactive Brokers US stock commissions and quoted spreads (1 bp on `GLD`, 2 bps on `SLV`), and the portfolio runs before tax because `gold-silver-ratio-hourly` holds short positions. The harness's default benchmark is passive buy-and-hold across the union of tickers (`GLD` and `SLV`).

**Verdict label: rejected.** Look-ahead oracle, **position** (30.40% mean gross exposure, 32.52% time in market), **risk-free rate** (`DTB3`), and **regulated venues** passed. **Deflated Sharpe ratio** (**DSR 0.931** vs 0.95 over 1 trial), **StepM** (does not reject zero alpha at a 10% family-wise error rate), and **excess after costs and tax** (**−0.000055** a period against passive `GLD`+`SLV` buy-and-hold) failed, alongside warnings for **trading speed** (costs took **36%** of gross Sharpe, above Carver's one-third limit, #391), short positions outside UK tax rules (`tax`), default 0.20%/yr borrow fee (#554), Yahoo survivorship (#231), no historical crisis windows covered (#557), lower tail exponent 0.98 ± 0.06 (#455), and bad ticks (#441, #439).

By sharp contrast, an **equal-weight `1/N` portfolio of the exact same three strategies achieved `candidate`** (DSR **0.980** pass, **StepM pass**, **trading speed 29% pass**, net Sharpe **+1.22**, max drawdown **−6.3%**):

| Portfolio, sleeve, or benchmark (2024-01-04 to 2026-12-01, net) | Total | Ann. ret. | Ann. vol. | Raw Sharpe | Max DD | Costs (% cap / % SR) | Mean gross | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **`commodities-hourly-minvar` (`shrunk_min_variance`, 140)** | **+53.0%** | **+15.8%** | **18.6%** | **+0.88** | **−17.3%** | 27.2% (36%, fail) | 30.4% | `rejected` (DSR 0.931) |
| **`1/N` of the same 3 strategies** | **+26.3%** | **+8.4%** | **6.8%** | **+1.22** | **−6.3%** | 9.7% (29%, pass) | 10.7% | `candidate` (DSR 0.980, StepM pass) |
| Cash (`DTB3`) | +13.4% | +4.4% | 0.3% | +16.41 | 0.0% | — | 0.0% | benchmark |
| Buy-and-hold (`GLD` + `SLV`) | +79.8% | +22.4% | 33.7% | +0.77 | −56.7% | — | 100.0% | benchmark |
| Sleeve: `gold-silver-ratio-hourly` | +24.0% | +7.7% | 5.5% | +1.38 | −5.5% | — | — | `candidate` |
| Sleeve: `precious-metals-overnight-gld` | +53.6% | +15.9% | 19.2% | +0.87 | −21.0% | — | — | `rejected` |
| Sleeve: `commodity-etf-intraday-momentum-rod` | −1.0% | −0.3% | 2.4% | −0.13 | −6.6% | — | — | `rejected` |

**The thesis was refuted on its central weighting hypothesis (`shrunk_min_variance` lost decisively to `1/N`), while its diversification and cash-beating claim held:**

- Both portfolios beat three-month Treasury bills (+13.4%) in every single calendar year and protected capital during the 2026 precious-metals pullback (`GLD`+`SLV` −30.2%):
  - **2024:** `minvar` +7.45%, `1/N` +6.34%, `DTB3` +5.13%, `GLD`+`SLV` +26.32%.
  - **2025:** `minvar` +33.96%, `1/N` +13.45%, `DTB3` +4.22%, `GLD`+`SLV` +103.87%.
  - **2026:** `minvar` +6.32%, `1/N` +4.68%, `DTB3` +3.54%, `GLD`+`SLV` −30.17%.
- **Yet `shrunk_min_variance` nearly tripled volatility (18.6% vs 6.8%), nearly tripled max drawdown (−17.3% vs −6.3%), tripled turnover (36.6% vs 13.2%), failed `trading speed` (36% vs 29%), and dropped Sharpe from +1.22 to +0.88 relative to `1/N`.**

## Sleeve correlations and why `shrunk_min_variance` acted as a time multiplexer

The three hourly return streams are nearly orthogonal — pairwise hourly net return correlations are **+0.030** (`gold-silver-ratio-hourly` vs `precious-metals-overnight-gld`), **−0.008** (`gold-silver-ratio-hourly` vs `commodity-etf-intraday-momentum-rod`), and **+0.006** (`precious-metals-overnight-gld` vs `commodity-etf-intraday-momentum-rod`).

Inspecting the actual weights returned by `portfolios.weights` across all 5,071 hourly bars explains why `shrunk_min_variance` behaved so differently from a low-variance blend:

| Sleeve | Active bars (% of 5,071) | Mean weight when active | Received 100% weight when active |
| --- | --- | --- | --- |
| `gold-silver-ratio-hourly` | 578 (11.4%) | 94.4% | 81.3% of active bars |
| `precious-metals-overnight-gld` | 721 (14.2%) | 90.2% | 86.7% of active bars |
| `commodity-etf-intraday-momentum-rod` | 474 (9.3%) | 90.9% | 87.1% of active bars |

- **Only 2.4% of hourly bars (124 of 5,071) had two or more sleeves active simultaneously** (32.5% had at least one active sleeve).
- Because `portfolios.weights` evaluates each sleeve's trailing 140-bar covariance from its **current** holdings (`shares`) and assigns weight `0` to any sleeve currently in cash, whichever single sleeve happened to be open received **100% of portfolio capital** on **81%–87%** of its active bars.
- Instead of suppressing the 19.2%-vol overnight sleeve or diversifying risk, `shrunk_min_variance` acted as a **full-notional time multiplexer**: allocating 100% every night to `precious-metals-overnight-gld` (driving portfolio volatility to 18.6% and return to +53.0%, almost identical to standalone `precious-metals-overnight-gld`'s 19.2% and +53.6%) and 100% at `14:30` ET to the negative-Sharpe `commodity-etf-intraday-momentum-rod` sleeve (tripling its turnover and pushing costs over Carver's one-third limit).
- By contrast, static `1/N` capped each time-disjoint sleeve at one-third of capital even when the other two sat in bills — keeping volatility at 6.8%, drawdown at −6.3%, costs at 29% of gross Sharpe, and lifting the combined portfolio to **`candidate`** (Sharpe +1.22, DSR 0.980, StepM pass).

## What it did without

- **A multi-cycle hourly ETF record (`wanted: polygon-us-etf-intraday`).** Yahoo Finance's ~730-day hourly history spans only the 2024–2026 gold/silver bull run and its 2026 pullback, excluding multi-year precious-metals bear markets (2011–2015, 2021–2022) and historical crisis windows (#557). Recorded `polygon-us-etf-intraday` under `wanted` (#1039).
- **Realized-return covariance estimation for time-disjoint sleeves.** For sparse intraday sleeves that rarely hold positions on the same bar, fitting covariance weights from each sleeve's instantaneous current shares turns `shrunk_min_variance` into a 100% single-sleeve allocator whenever only one sleeve is open. Future revisions of this portfolio should test static `weighting: equal` (already `candidate` here) or drop the negative-Sharpe `commodity-etf-intraday-momentum-rod` sleeve to pair `gold-silver-ratio-hourly` with `precious-metals-overnight-gld` cleanly.

## Literature issues opened

None new. Ledoit & Wolf (2004) is reviewed in `docs/literature/honey-shrunk-covariance.md`, DeMiguel, Garlappi & Uppal (2009) is reviewed in `docs/literature/`, and all three member strategies already track their own sources.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −14.44 to −14.43, and the largest drawdown stays at 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
