# Biopharma post-jump pullback and volatility-compression reversion

Built for #3796 to test a price-and-volatility proxy for Corwin's (2003) post-catalyst / post-SEO stabilization across the 13 registered biopharma equities while exact Form 424B5 and ClinicalTrials.gov calendars wait on #3804. This thesis was written before any backtest.

## In brief

- **Claim:** Biopharma stocks that pull back after a 63-day surge and show volatility compression rebound as temporary supply clears.
- **Rule:** Weekly, hold biopharma stocks with 63-day return above +20%, 10-day return below −5%, and 5-day volatility below 20-day volatility, inverse-63d-vol weighted, capped at 33%; else bills.
- **Result:** Net Sharpe −0.17 vs. +0.60 (1962–2026), max drawdown −49.5%, DSR 0.09; rejected.

## The claim

In clinical-stage biopharma, positive trial catalysts frequently trigger sharp multi-week rallies immediately followed by underwritten secondary offerings (SEOs) or profit-taking pullbacks. Corwin (2003) shows that large SEOs following strong pre-offer run-ups experience temporary inelastic-demand price pressure. Entering once short-term realized volatility compresses below medium-term volatility should capture post-supply stabilization while avoiding unresolved clinical crashes.

## The mechanism

- **Run-up filter (`return(price, 63) > 0.20`):** Isolates stocks that recently experienced a positive repricing event (such as a clinical readout or guidance beat).
- **Pullback filter (`return(price, 10) < -0.05`):** Captures the post-catalyst / post-offering supply digestion dip.
- **Volatility compression (`volatility(price, 5) < volatility(price, 20)`):** Waits for acute post-event turbulence to subside before entering.
- **Inverse-volatility sizing:** Caps any single biotech at 33% and weights inversely by 63-day volatility; idle cash earns Treasury bills.

Counter-arguments:

- **Proxy noise:** Without Form 424B5 filings (#3804), a 10-day pullback after a 63-day rally can reflect a fundamental reversal rather than technical SEO supply overhang.
- **Low trade frequency:** Requiring all three conditions simultaneously on weekly bars may leave the strategy in Treasury bills most of the time.

## The sources

- Corwin, S. A. (2003). The determinants of underpricing for seasoned equity offers. *The Journal of Finance* 58(5), 2249–2279.

## The exact rule

- Tickers: `KOD`, `REGN`, `EYPT`, `OCUL`, `BIIB`, `GILD`, `AMGN`, `ABBV`, `BMY`, `JNJ`, `LLY`, `MRK`, `PFE`.
- Horizon: `weekly`.
- Gate: `return(price, 63) > 0.20 and return(price, 10) < -0.05 and volatility(price, 5) < volatility(price, 20)`.
- Sizing: `inverse_volatility` over 63 daily bars, `side: long`, `cap: 0.33`.
- Benchmark: 1/N buy-and-hold of the 13 stocks.

## The result expected, and what refutes it

Expected: positive in-market return over bills and high capital efficiency during post-jump stabilization windows.

Refuted if the strategy fails to clear exposure-matched buy-and-hold or holds too rarely to pass the minimum gross exposure gate.

## The result

The test: `uv run python scripts/backtest.py biotech-post-jump-stabilization --verbose`, on Yahoo Finance daily bars for 13 biopharma equities from 1962-04-10 to 2026-12-18 (16,282 periods), rebalanced weekly. Idle cash earned FRED's three-month bill rate (`DTB3`). It was run once (1 trial).

**Verdict label: rejected.** Look-ahead oracle, maximum drawdown (41.9% vs. 50% cap), position (2.21% mean gross exposure), and trading speed (costs 30% of gross Sharpe) passed. It failed deflated Sharpe ratio (0.297 vs. 0.95 over 1 trial), StepM, excess after costs and tax (monthly Sharpe gap −0.1821, one-sided $p = 0.9998$), and pool candidate (`null p = 0.996`, in-market PSR 0.535 vs. 0.95).

| Metric | Strategy, net | Benchmark (reset weekly) | 1/N buy and hold |
| --- | --- | --- | --- |
| Total | +1,099.2% | +3,781,607.5% | — |
| A year | +3.9% | +17.7% | +16.9% |
| Volatility | 6.6% | 21.8% | — |
| Sharpe ratio | −0.07 | +0.62 | +0.59 |
| Sortino ratio | −0.10 | +0.92 | — |
| Max drawdown | −41.9% | −47.5% | −49.8% |

- **Costs & exposure:** Costs 1,175.0% of initial capital (over 64 years); turnover 0.7% a rebalance; mean gross exposure 2.2%; time in market 8.0%; capital efficiency −19.6%; DSR 0.30 (1 trial); beta to benchmark 0.06; exposure-matched null $p = 0.996$ (0.4th percentile).
- **After the source (Corwin, 2003, split at 1998-12-31):** Over 7,034 post-sample periods, net Sharpe was +0.17 against the benchmark's +0.76 (mean excess −0.062% a period).

**What the result means.** A pure price-and-volatility pullback proxy is refuted: without actual SEC Form 424B5 offering dates/prices or ClinicalTrials.gov Phase 3 completion dates (#3804), buying 10-day dips after 63-day rallies captures fundamental exhaustion rather than temporary SEO supply digestion, losing 0.056% per in-market period against bills, after the costs of each exit. Testing the true Corwin (2003) SEO anchor and pre-catalyst run-up effects requires the event calendars tracked in #3804.
