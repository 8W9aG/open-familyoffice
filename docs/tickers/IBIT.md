---
ticker: IBIT
written: 2026-12-31T23:42:00Z
quarter: 2026Q4
data_through: 2026-12-31
driver: ""
summary: >-
  IBIT is BlackRock's spot Bitcoin exchange-traded fund on Nasdaq, charging a 0.25%
  sponsor fee with Coinbase Custody as primary bitcoin custodian. Across its first
  three years (2024-01-11 to 2026-12-31), it returned 1.53% a year at 49.21% annual
  volatility with a 65.27% unrecovered drawdown and 0.423 daily correlation to SPY.
  Our store captures daily Nasdaq price and volume but lacks daily ETF creation flows
  and options implied volatility.
sources:
  - https://www.ishares.com/us/products/333011/ishares-bitcoin-trust-etf
  - https://www.sec.gov/edgar/browse/?CIK=0001980994
  - https://www.nasdaq.com/market-activity/etf/ibit
  - https://www.cmegroup.com/markets/cryptocurrencies/cme-cf-cryptocurrency-benchmarks.html
  - https://doi.org/10.1080/0015198X.2025.2458054
  - https://doi.org/10.1007/s10614-025-10998-x
  - https://doi.org/10.5195/ledger.2025.393
  - https://doi.org/10.1111/jofi.12727
---

## 1. What it is

iShares Bitcoin Trust ETF (`IBIT`) is a US spot Bitcoin exchange-traded product structured as a Delaware statutory trust. iShares Delaware Trust Sponsor LLC, an indirect subsidiary of BlackRock, sponsors the trust. `IBIT` began trading on Nasdaq on 2024-01-11 and seeks to reflect the price of bitcoin before expenses and liabilities.

The trust values its holdings using the CME CF Bitcoin Reference Rate – New York Variant. Coinbase Custody Trust Company, LLC serves as the primary bitcoin custodian, with Anchorage Digital Bank N.A. added as an additional custodian. BlackRock Fund Advisors and The Bank of New York Mellon support administrative and operational functions.

`IBIT` carries a 0.25% annual sponsor fee. Its 30-day median bid-ask spread on Nasdaq is 0.04% (4 basis points, recorded in `registry/tickers/IBIT.yaml`). Options on `IBIT` launched on Nasdaq on 2024-11-19. On 2025-07-29, the SEC approved orders allowing in-kind creations and redemptions for crypto asset ETPs, replacing the initial cash-only model.

`IBIT` trades during standard US equity hours (09:30 to 16:00 New York time), leaving overnight and weekend bitcoin moves to gap at the next open. Unlike `BTC-USD` on Coinbase (`registry/tickers/BTC-USD.yaml`), `IBIT` clears through standard brokerage accounts with no crypto-exchange custody fees. Under `open_familyoffice/tax.py`, US tax law treats `IBIT` as a grantor-trust ETP rather than a 1940 Act regulated investment company. US individual gains follow capital-gains rules, and wash-sale rules apply.

## 2. Who runs it

The trust has no officers or directors of its own. iShares Delaware Trust Sponsor LLC manages and operates the trust on behalf of BlackRock.

- **Jay Jacobs (Director, President, and Chief Executive Officer of the Sponsor).** Jacobs is a Managing Director at BlackRock and US Head of Equity ETFs. He succeeded Shannon Ghia in March 2026 as Director, President, and CEO of iShares Delaware Trust Sponsor LLC. No Form 4 insider filings for `IBIT` exist in our local `sec-insiders` store.
- **Shannon Ghia (Former President and CEO of the Sponsor).** Ghia served as Managing Director at BlackRock and principal executive officer of the Sponsor from launch through March 2026. She stepped down in March 2026.
- **Bryan Bowers (Director and Chief Financial Officer of the Sponsor).** Bowers serves as Director and CFO of iShares Delaware Trust Sponsor LLC and signs financial statements for the trust.
- **Robert Mitchnick (Global Head of Digital Assets, BlackRock).** Mitchnick leads BlackRock's digital-asset strategy and represents the firm on `IBIT` institutional adoption, custody, and creation-redemption mechanics.

**Hindsight.** Leadership changes at an ETF sponsor are operational governance facts, not return-forecasting edges.

## 3. The data

`registry/tickers/IBIT.yaml` reads daily OHLCV bars from `yahoo-finance` under symbol `IBIT` (`2024-01-11` through `2026-12-31`, 746 bars). The series has zero gaps exceeding 7 calendar days. The longest gap is 4 days over the Martin Luther King Jr. Day holiday (`2024-01-12` to `2024-01-16`). Yahoo Finance adjusts `Close` and `Adj Close` for splits and distributions, and `IBIT` pays no cash dividend.

- **Short sample window.** `IBIT` has less than three full calendar years of trading history. Any single-ticker backtest has wide Sharpe confidence intervals (`±0.58` on passive `IBIT`).
- **Timestamp mismatch with 24/7 spot Bitcoin.** `IBIT` closes at 16:00 New York time on US equity weekdays, whereas `BTC-USD` records 00:00 UTC bars seven days a week. That closing-time offset explains why daily `IBIT` and `BTC-USD` returns correlate at `0.822` rather than `1.00`.
- **Missing series (`wanted:`).** Our store lacks daily ETF net creation and redemption flows, daily shares outstanding, and NAV premiums or discounts. It also lacks `IBIT` options implied volatility and skew.

## 4. How it behaves

From `2024-01-11` to `2026-12-31` (746 bars, 745 daily returns), `IBIT` returned `1.53%` a year at `49.21%` annualised volatility. Its Sharpe ratio over `DTB3` is `0.19 ± 0.58`. After rallying from its launch close through `2025-10-06`, `IBIT` suffered a `65.27%` drawdown through `2026-12-16` that remained unrecovered at `data_through`.

Return tails are heavier than normal, with skewness `0.08`, excess-peaked kurtosis `4.72` (normal = 3), lower Hill tail alpha `3.00 ± 0.49`, and upper Hill tail alpha `4.33 ± 0.71`. Autocorrelations sit near two Bartlett standard errors (`SE = 0.037`): lag-1 raw autocorrelation is `-0.060` (`0.088` absolute), lag-5 is `0.062`, and lag-21 is `0.072`. Day-of-week and month-of-year means all lie within two standard errors of zero.

Across `VIXCLS` and `T10Y2Y` market conditions, `IBIT` spent `98.9%` of sessions (`n = 737`) in condition 2 (`+0.078%/day ± 0.112%`, daily std `3.035%`). During the `1.1%` of sessions (`n = 8`) in high-volatility stress condition 4, `IBIT` averaged `-2.144%/day ± 2.550%` with `7.211%` daily volatility.

Benchmark regressions (`n = 744`) reveal strong equity integration relative to earlier spot Bitcoin history:

| Benchmark | n | Corr | Beta (NW) |
| :--- | ---: | ---: | ---: |
| `SPY` | 744 | 0.423 | 1.28 ± 0.18 |
| `AGG` | 744 | 0.021 | 0.22 ± 0.44 |
| `GLD` | 744 | 0.197 | 0.43 ± 0.10 |
| `BTC-USD` | 744 | 0.822 | 0.90 ± 0.03 |

The latest dependency-graph build records no usable directed edge involving `IBIT`.

## 5. What drives it

- **Spot wrapper cost and roll-drag elimination.** [Hornback & Whaley (2025)](../literature/spot-bitcoin-etfs-struggle-worth-it.md) document over \$75 billion in first-year US spot Bitcoin ETF inflows and 19–25 bps fee compression. They also show elimination of the contango roll drag in `BITO`.
- **Intraday US-hours price discovery.** [Mohamad (2025)](../literature/bitcoin-etf-price-discovery.md) finds major US spot Bitcoin ETFs (`IBIT`, `FBTC`, `GBTC`) led 5-minute Bitcoin price discovery roughly 85% of the time in 2024. That institutional channel helps explain why `IBIT` carries a `0.423` correlation and `1.28` beta to `SPY`.
- **ETF asset flows and equilibrium levels.** [Guliyev & Ahmadova (2025)](../literature/bitcoin-etf-flows-cointegration.md) find 10%-level cointegration between spot Bitcoin ETF net assets and Bitcoin prices across 2024–2025 using FMOLS, DOLS, and CCR. When institutional flows reverse into sustained redemptions, price pressure runs in the opposite direction.
- **ETF arbitrage and volatility transmission.** [Ben-David, Franzoni & Moussawi (2018)](../literature/etf-volatility-arbitrage.md) show that ETF arbitrage imports non-fundamental liquidity shocks from equity markets into underlying assets. Related spot-crypto foundations appear in [Liu & Tsyvinski (2021)](../literature/bitcoin-risks-and-returns.md), [Makarov & Schoar (2020)](../literature/crypto-trading-and-arbitrage.md), and [Griffin & Shams (2020)](../literature/bitcoin-tether-manipulation.md).

## 6. What the project knows

`IBIT` is newly registered in `registry/tickers/IBIT.yaml`. No prior draw in `registry/draws/` or earlier strategy in `backtests/` traded `IBIT` before this quarter's onboarding.

Related work on spot Bitcoin (`docs/tickers/BTC-USD.md`) tested ten zero-equity-ticker `btc-*` strategies over 2015–2026. All ten achieved near-zero `Mkt-RF` exposure (`-0.033` to `0.080`). Six cleared both Deflated Sharpe Ratio and StepM gates by combining `BTC-USD` with `GLD` and US Treasuries (`VGIT`, `GOVT`, `VGSH`) under trend and volatility controls. Testing whether those mechanics transfer to `IBIT` over its shorter 2024–2026 institutional window is the primary open question.

## 7. This quarter

### The quarter's news

`2026Q4` marked the sharpest redemption wave since spot Bitcoin ETFs launched in January 2024. Institutional outflows accelerated across October, November, and early December. Rising real rates, macro risk-off sentiment, and crypto-security concerns drove redemptions across the complex, with `IBIT` leading withdrawals.

- **2026-10-28 (FOMC rate hold at 3.75%–4.00%).** The Federal Reserve announced its decision at 14:00 New York time during the regular Nasdaq session. `IBIT` closed `+0.96%` (`+0.62%` versus `SPY`).
- **2026-11-19 (Record single-day `IBIT` outflow).** Heavy institutional selling pushed `IBIT` to its largest single-day redemption since launch during the regular session. `IBIT` closed `-0.79%`, outperforming a weaker equity market (`+1.17%` versus `SPY`).
- **2026-12-09 (FOMC 25 bps hike to 4.00%–4.25%).** The Federal Reserve announced its rate increase during the regular Nasdaq session. `IBIT` rallied `+5.66%` (`+5.61%` versus `SPY`) in a short-covering bounce off early-December lows.

`gdelt` has no series for `IBIT`. Sentiment coverage is therefore Not applicable.

### Ahead

Into `2027Q1`, key scheduled catalysts for `IBIT` include the January and March 2027 FOMC policy decisions and mid-February `2026Q4` 13F ownership filings. Institutional adoption of BlackRock's lowered in-kind creation-redemption minimum also remains in focus. `IBIT` carries no scheduled index rebalance, dividend ex-date, or futures roll date.

## 8. Ideas

Every idea below is a testable hypothesis derived from this report and requires out-of-sample verification (`data_through: 2026-12-31`).

- **Spot-versus-futures roll-drag spread (`IBIT` long, `BITO` short).** Source: [Hornback & Whaley (2025)](../literature/spot-bitcoin-etfs-struggle-worth-it.md). Test: hold `IBIT` long and `BITO` short monthly. Refuted if net Sharpe after spreads and borrow costs fails to beat cash or `Mkt-RF` turns positive. (`data_through: 2026-12-31`)
- **Hard-asset trend-filtered inverse-volatility triad (`IBIT`, `GLD`, `VGIT`).** Source: [Liu & Tsyvinski (2021)](../literature/bitcoin-risks-and-returns.md) and `docs/tickers/BTC-USD.md`. Test: monthly trend-gated inverse-volatility portfolio targeting low annual volatility with zero equity tickers. Refuted if `Mkt-RF` exceeds `0.15` or net Sharpe trails 1/N buy-and-hold. (`data_through: 2026-12-31`)
- **VIX-calm regime gate on `IBIT` and `GLD`.** Source: Condition 4 stress behaviour (`-2.144%/day`) and [Ben-David, Franzoni & Moussawi (2018)](../literature/etf-volatility-arbitrage.md). Test: hold `IBIT` only when `VIXCLS` stays calm and `IBIT` trends up, rotating otherwise to `GLD` or bills. Refuted if drawdown and Sharpe fail to beat passive `IBIT`. (`data_through: 2026-12-31`)
- **Dual-momentum hard-asset rotation (`IBIT`, `GLD`, `SLV`, `VGIT`).** Source: [Guliyev & Ahmadova (2025)](../literature/bitcoin-etf-flows-cointegration.md) and `docs/tickers/IBIT.md`. Test: monthly cross-asset momentum selecting top non-equity sleeves with positive trend and inverse-volatility weighting. Refuted if net Sharpe trails equal-weight buy-and-hold after spreads. (`data_through: 2026-12-31`)
- **Macro dollar and real-yield filters (`DTWEXBGS`, `DFII10`) on `IBIT` and `GLD`.** Source: `docs/tickers/BTC-USD.md` and `docs/tickers/IBIT.md`. Test: scale `IBIT` and `GLD` exposure when the trade-weighted dollar or 10-year TIPS real yield falls. Refuted if conditional Sharpe trails unconditional holding. (`data_through: 2026-12-31`)
