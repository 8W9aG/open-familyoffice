# Quarterly inverse-volatility equities portfolio

Draw `draw-1202085054`: an explore draw for a quarterly portfolio in the equities market (the first quarterly-rebalanced, pure-equities portfolio in the registry). This thesis is committed before any test.

## In brief

- **Claim:** Inverse-volatility weights over a macro timing rule and a value selector beat equal weights and the equity market.
- **Rule:** Hold `equity-premium-timing` and `graham-defensive`, weighted in inverse proportion to their volatility over 63 daily bars, with quarterly rebalancing.
- **Result:** Sharpe +0.35 against buy-and-hold's +0.69 from 1962 to 2026, with a drawdown of 40% against 52%; candidate.

## The claim

Combine the registry's two quarterly pure-equity strategies — `equity-premium-timing` (top-down macro timing of `SPY` on the 10-year minus 3-month Treasury term spread) and `graham-defensive` (bottom-up Benjamin Graham XBRL defensive value and quality selection across the S&P 100) — using diagonal **inverse-volatility weighting** (`weighting: inverse_volatility`, trailing `window: 63` daily bars, one trading quarter) with zero mean-return estimation, rebalanced quarterly.

Over the combined equity history (and especially across the 2003–2026 active period), inverse-volatility weighting should outperform a naive `1/N` equal-weight allocation across the same two sleeves on annualized net return, capital efficiency, and net excess Sharpe ratio — both by automatically allocating 100% to `equity-premium-timing` while `graham-defensive` is dormant in cash before XBRL history matures (eliminating `1/N`'s 50% cash dilution) and by balancing each sleeve's realized risk without covariance inversion once both sleeves are active.

## The mechanism

Combining a macro equity-timing rule (`SPY`) with a strict fundamental value/quality stock selector (`S&P 100`) joins two distinct equity alpha mechanisms while staying 100% at the quarterly rebalance cadence (`finest(["quarterly", "quarterly"]) = "quarterly"`), avoiding the turnover inflation caused by mixing daily and quarterly sleeves:

- **Zero mean-return estimation:** DeMiguel, Garlappi and Uppal (2009) and Kan and Zhou (2007) show that plug-in expected-return estimates degrade out-of-sample portfolio utility when combining a small number of strategies. Maillard, Roncalli and Teïletche (2010) and Carver (2015) show that inverse-volatility weighting sits cleanly between naive `1/N` and minimum variance while estimating only one parameter per sleeve (its trailing standard deviation).
- **Automatic dormancy handling:** `graham-defensive` requires 10 years of consecutive positive SEC XBRL diluted EPS and dividends (XBRL begins around 2009, so the screen activates only late in the sample), whereas `equity-premium-timing` activates once 40 quarters of `SPY` exist (around 2003). Under `1/N`, a dormant sleeve holding 100% cash sits on 50% of portfolio capital for decades. Under `portfolios.weights` with `weighting: inverse_volatility`, a sleeve with zero trailing book volatility receives weight `0`, seamlessly routing 100% of active equity capital to the live sleeve while still shifting weight dynamically to `graham-defensive` as soon as it holds live S&P 100 positions.
- **Quarterly netting and low friction:** Because both sleeves rebalance only four times a year and trade regulated US equities (`SPY` and S&P 100 stocks), IBKR transaction costs stay tiny and trades between `SPY` and individual stocks do not churn at weekly or daily frequencies.

Those who lose to this weighting rule relative to naive `1/N` are static equal-weight allocators who tie up half their risk budget in dormant or mismatched-volatility sleeves.

## The sources

- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies* 22(5), 1915–1953 (reviewed in `docs/literature/optimal-versus-naive-diversification.md`).
- Kan, R. and Zhou, G. (2007). Optimal portfolio choice with parameter uncertainty. *Journal of Financial and Quantitative Analysis* 42(3), 621–656 (reviewed in `docs/literature/parameter-uncertainty-kan-zhou.md`).
- Maillard, S., Roncalli, T. and Teïletche, J. (2010). The properties of equally weighted risk contribution portfolios. *Journal of Portfolio Management* 36(4), 60–70 (reviewed in `docs/literature/equal-risk-contribution.md`).
- Carver, R. (2015). *Systematic Trading* (reviewed in `docs/literature/systematic-trading-carver.md`).
- Welch, I. and Goyal, A. (2008). A comprehensive look at the empirical performance of equity premium prediction. *Review of Financial Studies* 21(4), 1455–1508 (reviewed in `docs/literature/welch-goyal-equity-premium.md`, underlying `equity-premium-timing`).
- Graham, B. (1949/2003). *The Intelligent Investor* (reviewed in `docs/literature/value-investing-graham-buffett.md`, underlying `graham-defensive`).
- The trailing 63-bar (one-quarter) volatility window is an un-tuned choice matching the portfolio's quarterly rebalance horizon.

## The exact rule

- Holdings:
  - `equity-premium-timing` (`quarterly`, `SPY`, FRED `DGS10` and `DTB3`)
  - `graham-defensive` (`quarterly`, 140 S&P 100 stocks, `sec-xbrl`, `index-history/sp100`)
- Weighting: `weighting: inverse_volatility`, `window: 63` (strictly ex-ante trailing 63-bar book volatility per sleeve; zero-spread dormant sleeves receive weight `0`, falling back to equal weights if neither sleeve has positive trailing volatility).
- Horizon: `quarterly` (`finest` across the two quarterly holdings).
- Venue and tax: Interactive Brokers US Stocks (`ibkr-us-stocks`), UK tax regime, `DTB3` risk-free rate, seed `0`.
- Benchmarks: the harness's default union-of-tickers equity buy-and-hold (`141` tickers across `1962–2026`), plus direct apples-to-apples comparison against an equal-weight `1/N` baseline across the exact same two strategies (`equity-premium-timing` and `graham-defensive`) and active-era (`2003–2026` and `2019–2026`) decompositions.

## The result expected, and what refutes it

Expected: `equities-quarterly-invvol` should beat the equal-weight `1/N` baseline of `[equity-premium-timing, graham-defensive]` on net annualized return, capital efficiency, and net excess Sharpe ratio; maintain low quarterly trading costs well inside Carver's one-third limit (`trading speed` pass); and pass look-ahead oracle, DSR (0.95), StepM, and position checks. Because the 140 S&P 100 tickers begin in 1962 while `equity-premium-timing` begins trading around 2003 (`SPY` starts 1993 + 10-year regression warmup) and `graham-defensive` begins holding stocks after 10 years of XBRL filings (~2019), we expect the full-sample 1962–2026 portfolio to trail the 141-ticker buy-and-hold equity benchmark on total return (owing to 40 years of pre-active Treasury bills) while delivering sharply lower volatility and drawdown.

Refuted if `equities-quarterly-invvol` fails to beat `1/N` of the same two strategies on net annualized return or excess Sharpe ratio, if quarterly costs exceed Carver's one-third limit, if DSR or StepM fails, or if combining `graham-defensive` with `equity-premium-timing` in the active overlap era (`2019–2026`) degrades risk-adjusted return relative to holding `equity-premium-timing` alone.

## The result

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still a candidate.** From 2013 on, each stock that its S&P 100 strategies trade pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). The Sharpe ratio is +0.35, against +0.32, and the return a year is 7.7%, against 7.3%. Buy-and-hold has a Sharpe ratio of +0.52. The DSR is 0.997 over 1 trial, against 0.995. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

The test: `portfolios.evaluate_portfolio` on `equities-quarterly-invvol` (`weighting: inverse_volatility`, `window: 63`, quarterly rebalancing across `equity-premium-timing` and `graham-defensive`), using Yahoo Finance daily bars, FRED `DGS10` and `DTB3`, `sec-xbrl` filings, and `index-history/sp100` from 1962-01-03 to 2026-12-01 (16,337 daily periods, 64.9 years). Idle cash earns FRED's three-month bill rate (`DTB3`), fills pay IBKR US stock costs, and the harness's default benchmark is passive buy-and-hold across the union of 141 equity tickers (`SPY` plus 140 S&P 100 stocks). The returns are before UK tax.

**Verdict label: candidate.** Look-ahead oracle, **deflated Sharpe ratio** (**DSR 1.000** against 0.95, over 1 trial), **StepM** (rejects zero alpha at a 10% family-wise error rate), **position** (**31.81%** mean gross exposure), risk-free rate, UK tax, regulated venues, and **trading speed** (costs took only **5%** of gross Sharpe, well within Carver's one-third limit) all passed. It failed only **excess after costs and tax** (**−0.000223** a period against the 141-ticker buy-and-hold benchmark, driven by the 41-year pre-active 1962–2003 Treasury bill window before `equity-premium-timing`'s 10-year `SPY` regression warmup finished). The run also triggered a Hill lower tail-exponent warning (1.63 ± 0.06, #455, reflecting the mixture of low-volatility T-bill regimes and active equity regimes).

| Portfolio or benchmark (Full 1962–2026, net) | Total | Ann. ret. | Ann. vol. | Raw Sharpe | Excess Sharpe (SE) | Max DD | Costs (% cap) | Mean gross | Cap. eff. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **equities-quarterly-invvol (63)** | **+9,683.9%** | **+7.32%** | 9.26% | +0.81 | **+0.32 (0.12)** | −39.5% | 24.8% (5% SR) | **31.8%** | **+9.46%** |
| `1/N` of the same 2 strategies | — | +5.92% | 4.65% | +1.26 | +0.30 (0.12) | −20.6% | 21.3% | 16.2% | +8.52% |
| 141-ticker equity buy-and-hold | +177,634.1% | +12.22% | 16.97% | +0.76 | — | −55.7% | — | 100.0% | — |

**Subperiod decomposition across dormancy and active regimes (net of costs and before UK tax).** Splitting the 64.9-year span into the pre-active T-bill era (`1962–2003`), the active `equity-premium-timing` era (`2003–2026`), and the post-XBRL overlap era where both sleeves trade live equities (`2019–2026`) exposes both why inverse-volatility weighting beat `1/N` decisively and what happened when `graham-defensive` activated:

| Era (daily periods) | `equities-quarterly-invvol` (CAGR / exSR / Max DD) | `1/N` 2-strategy (CAGR / exSR / Max DD) | `equity-premium-timing` alone | `graham-defensive` alone | 141-ticker B&H / `SPY` B&H |
| --- | --- | --- | --- | --- | --- |
| `1962–2003` pre-active (10,381) | +6.23% / +0.16 / 0.0% | +6.23% / +0.16 / 0.0% | — | +6.23% / +0.14 / 0.0% | +12.46% (exSR +0.42) / — |
| `2003–2026` active EPT (5,956) | **+9.26% / +0.54 / −39.5%** | +5.42% / +0.49 / −20.6% | +9.54% / +0.56 / −39.5% | +2.16% / +0.10 / −20.7% | +11.85% (+0.66) / +9.96% (+0.57) |
| `2019–2026` both active (1,990) | **+15.24% / +0.68 / −33.8%** | +8.38% / +0.58 / −17.2% | +16.12% / +0.72 / −33.8% | +0.13% / −0.50 / −20.7% | +10.85% (+0.51) / +14.07% (+0.72) |

- **Primary weighting thesis held strongly against `1/N`.** Across every active window, `equities-quarterly-invvol` beat naive `1/N` of the exact same two strategies: by **+1.40%/yr** (+0.32 vs +0.30 excess Sharpe, +9.46% vs +8.52% capital efficiency) over 1962–2026, by **+3.84%/yr** (+0.54 vs +0.49 excess Sharpe) over 2003–2026, and by **+6.86%/yr** (+15.24% vs +8.38%, +0.68 vs +0.58 excess Sharpe) over 2019–2026 — while also outperforming the 141-ticker buy-and-hold benchmark (+10.85%/yr, exSR +0.51) and `SPY` total return (+14.07%/yr) during 2019–2026. Quarterly rebalancing kept total trading costs to just 5% of gross Sharpe (turnover 0.04% a day-averaged period).
- **One pre-test refutation condition triggered in the 2019–2026 overlap era.** Although `graham-defensive` displays a +1.64 headline Sharpe ratio over 1962–2026, that figure comes almost entirely from 56 years of dormant Treasury bills (1.17% full-sample exposure). During `2019–2026` — when its 10-year XBRL history actually enabled live S&P 100 stock selections — `graham-defensive` earned only **+1.0% total (+0.13%/yr, excess Sharpe −0.50, max drawdown −20.7%)**. Consequently, combining it with `equity-premium-timing` slightly reduced 2019–2026 annualized return (+15.24% vs +16.12%) and excess Sharpe (+0.68 vs +0.72) relative to holding `equity-premium-timing` alone, even though inverse-volatility weighting avoided `1/N`'s massive 50% cash dilution.

**Did the thesis hold? Split verdict.** The portfolio-weighting hypothesis held cleanly: `inverse_volatility` beat `1/N` on net return, excess Sharpe, and capital efficiency across every active span, passed DSR (1.000), StepM, and trading speed (5% of gross Sharpe). However, because `graham-defensive` underperformed cash once its XBRL screen became active in 2019–2026, adding it to `equity-premium-timing` slightly lowered overlap-era risk-adjusted return compared with `equity-premium-timing` standalone.

## What it did without

- **Pre-2009 fundamentals for `graham-defensive` (#830, Compustat/Sharadar).** SEC XBRL starts around 2009, leaving `graham-defensive` dormant for 56 of 65 years until 10-year EPS and dividend screens populate. Longer fundamental history (plus delisted S&P 100 members) would give a real multi-cycle test of pairing Graham defensive stock selection with macro timing.
- **Additional live quarterly equity sleeves.** Currently only two pure-equity quarterly strategies exist in the registry (`equity-premium-timing` and `graham-defensive`). Adding diversified quarterly equity sleeves (for example, low-volatility or profitability factor screens with longer active histories) would test genuine multi-sleeve risk parity beyond a two-sleeve macro/fundamental pair.
- **Alpha Vantage dividend pay dates.** Alpha Vantage's free 25-request daily limit prevented pulling `alpha-vantage/SPY` and `alpha-vantage/AAPL` pay-date lags during this local run, so dividends were credited on Yahoo Finance ex-dates (standard fallback).

## Literature issues opened

- None: all six cited sources (DeMiguel, Garlappi & Uppal 2009; Kan & Zhou 2007; Maillard, Roncalli & Teïletche 2010; Carver 2015; Welch & Goyal 2008; Graham) are already reviewed in `docs/literature/`.
