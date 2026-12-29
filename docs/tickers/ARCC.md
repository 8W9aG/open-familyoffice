---
ticker: ARCC
written: 2026-12-29T21:00:00Z
quarter: 2026Q4
data_through: 2026-12-28
driver: ""
summary: >-
  Ares Capital Corporation is the largest publicly traded U.S. Business Development
  Company, lending primarily floating-rate senior secured debt to U.S. middle-market
  companies. Over 22.2 years of daily total-return history, ARCC compounded at 11.90%
  a year almost entirely through cash dividends, while carrying a 1.06 SPY beta, near-zero
  bond and gold correlations, and a 79.37% financial-crisis drawdown.
sources:
  - https://www.sec.gov/edgar/browse/?CIK=0001287750
  - https://www.arescapitalcorp.com
  - https://www.businesswire.com/news/home/20250205005168/en/Ares-Capital-Corporation-Announces-CEO-Succession-Plan
  - https://www.businesswire.com/news/home/20261027005234/en/Ares-Capital-Corporation-and-MidCap-Financial-Investment-Corporation-Announce-Definitive-Merger-Agreement
  - https://www.sec.gov/Archives/edgar/data/1287750/000128775026000014/arcc-20260930.htm
---

## 1. What it is

Ares Capital Corporation (`ARCC`, CIK `1287750`) is a closed-end, externally managed specialty finance company. It operates as a Business Development Company (BDC) under the Investment Company Act of 1940. Ares Capital Management LLC, a subsidiary of Ares Management Corporation, manages the portfolio for a base management fee and performance-based incentive fees. As of September 30, 2026, `ARCC` held roughly $29.2 billion in investments at fair value across 636 portfolio companies. Its holdings concentrate in first-lien and second-lien floating-rate middle-market corporate loans (Q3 2026 Form 10-Q, 2026-10-27).

`ARCC` lists on the Nasdaq Global Select Market in U.S. dollars, with regular sessions from 09:30 to 16:00 Eastern time. On December 28, 2026, shares closed at $18.40. Trailing 252-day median daily dollar volume stands at $98.42 million, giving institutional-grade liquidity among listed credit vehicles. Our backtester applies the standard U.S. equity commission and slippage schedule in `open_familyoffice/costs/costs.py`.

Under U.S. tax law, `ARCC` elects Regulated Investment Company (RIC) status and distributes at least 90% of its investment company taxable income each year. Most BDC dividends are ordinary income rather than qualified dividends, though portions can be designated as interest-related dividends for non-U.S. holders or capital-gain distributions. In our tax model, U.S. taxable investors pay ordinary-income rates on recurring cash distributions and long-term capital-gains rates on price gains held over 12 months. For UK and Australian accounts, standard foreign-equity dividend and capital-gains rules apply without offshore reporting-fund barriers.

## 2. Who runs it

Leadership facts come from `ARCC` SEC proxy statements (DEF 14A) and press releases through `2026-12-28`. Our local `registry/tickers/ARCC.yaml` copy does not register `sec-insiders`, so our store holds no Form 4 insider-transaction filings for these officers.

- **Kort Schnabel (Chief Executive Officer).** Promoted internally to CEO effective April 30, 2025, succeeding Kipp deVeer (Business Wire release, 2025-02-05). Schnabel joined Ares in 2001 and previously served as Co-President of `ARCC`. He also co-heads the U.S. Direct Lending strategy in the Ares Credit Group. Before Ares, he worked at Walker Digital Corporation and Morgan Stanley. No restatements or enforcement actions appear in the cited filings.
- **Kipp deVeer (Executive Vice President and Director).** Served as CEO of `ARCC` until April 30, 2025. He then moved to an executive vice president and board role during the planned succession (Business Wire release, 2025-02-05).
- **Scott C. Lem (Chief Financial Officer and Treasurer).** Promoted internally within Ares, where he joined in 2003 (DEF 14A). He previously served as `ARCC` Chief Accounting Officer and Assistant Treasurer (2009–2013). He oversees finance for Ares public credit funds. No enforcement actions or restatements appear in the cited filings.
- **Mitchell Goldstein and Michael L. Smith (Co-Chairmen of the Board).** Both serve as Partners and Co-Heads of the Ares Credit Group and previously held Co-President roles at `ARCC` (DEF 14A). Goldstein joined Ares in May 2005 after serving as a Managing Director at Credit Suisse First Boston. Earlier he worked at Indosuez Capital and Bankers Trust. Smith co-leads direct lending and public credit oversight across Ares vehicles, including Ivy Hill Asset Management.

**Hindsight.** Long internal tenures and disciplined underwriting accompanied `ARCC`'s expansion into the largest listed BDC. That historical record describes past governance and never proves a future trading edge.

## 3. The data

`registry/tickers/ARCC.yaml` registers two sources: daily adjusted prices from `alpha-vantage-prices/ARCC` and SEC filing timestamps from `sec-edgar/1287750`.

- **Coverage and gaps.** Our price series runs from `2004-10-05` to `2026-12-28` (`5,593` daily bars, `5,592` returns). Median spacing is `1.0` trading day with zero gaps longer than seven calendar days (longest gap: `5` days from `2006-12-29` to `2007-01-03`).
- **Dividend adjustment importance.** Unadjusted price moved only from $15.02 (`2004-10-05`) to $18.40 (`2026-12-28`), whereas adjusted close rose from $1.51 to $18.40. Accurate dividend reinvestment adjustments drive nearly the entire total-return series.
- **Survivorship and missing fields.** **Survivorship:** `ARCC` is the largest surviving public BDC from the 2004 cohort, whereas several crisis-era BDC peers failed or merged at steep discounts. Our store lacks quarterly NAV-per-share series (to compute live price-to-NAV premiums or discounts), loan non-accrual rates, portfolio PIK-income shares, and `sec-insiders` Form 4 filings. Adding point-in-time quarterly NAV and non-accrual data would support fundamental valuation and credit-quality filters.

## 4. How it behaves

The numbers block from `scripts/ticker_profile.py ARCC` shows an income-heavy equity proxy that carries full stock-market beta alongside near-zero interest-rate duration.

- **Return, volatility, and Sharpe.** Over `22.2` years (`2004-10-05` to `2026-12-28`), `ARCC` delivered an `11.90%` annual total return with `31.66%` annual volatility and a Sharpe ratio over `DTB3` of `0.46 ± 0.21`.
- **Drawdowns and price arc.** The largest loss was `79.37%` from `2007-02-22` to `2009-03-05` (closing low $3.21), though shares recovered in `292` trading days as credit markets stabilized in 2009–2010. Shares hit an unadjusted closing high of $23.81 on `2025-02-04` before easing to $18.40 on `2026-12-28`.
- **Tails and volatility clustering.** Daily returns exhibit slight positive skew (`0.17`), heavy kurtosis (`28.48`), and Hill tail exponents just under `2.0` (`1.93 ± 0.12` lower, `1.91 ± 0.11` upper). Raw autocorrelation is mildly negative across lags (`-0.045` at lag 1, `-0.028` at lag 5, `-0.037` at lag 21, Bartlett IID SE `0.013`). Absolute-return autocorrelation is unusually persistent (`0.464` at lag 1, `0.442` at lag 5, `0.286` at lag 21), pointing to strong volatility clustering.
- **Calendar and macro regimes.** Mean daily returns peak on Thursdays (`+0.106% ± 0.065%`) and in December (`+0.149% ± 0.080%`) and July (`+0.122% ± 0.070%`), with weak means in February (`-0.018% ± 0.081%`) and September (`-0.012% ± 0.079%`). Under `VIXCLS` and `T10Y2Y` regimes, Condition 1 (low VIX, positive slope, `41.6%` of days) averages `+0.121% ± 0.024%/d` at `1.174%` daily standard deviation. Condition 3 (`1.7%` of days) averages `-0.794% ± 0.349%/d`, while Condition 4 (`7.7%` of days) reaches `4.582%` daily standard deviation.
- **Benchmarks and graph.** `ARCC` correlates `0.633` with `SPY` ($\beta = 1.06 \pm 0.05$) and `0.137` with `BTC-USD` ($\beta = 0.06 \pm 0.01$). Its daily correlation with `AGG` is `-0.004` ($\beta = -0.03 \pm 0.25$) and with `GLD` is `-0.002` ($\beta = -0.00 \pm 0.05$). The dependency graph has no usable edge for `ARCC` in the latest build.

## 5. What drives it

Three structural forces govern `ARCC` returns: post-2008 bank disintermediation, borrower credit-spread pricing, and the net-of-fee factor mix of private debt.

- **Bank substitution into middle-market lending.** [Direct Lenders in the U.S. Middle Market](../literature/direct-lenders-middle-market.md) (Davydiuk, Marchuk & Rosen, 2024) studies 53 BDCs across 2001–2023 and shows BDCs substitute directly for commercial banks after regulatory and credit-supply shocks.
- **Higher spreads for higher-leverage borrowers.** [Why Do Firms Borrow Directly from Nonbanks?](../literature/why-firms-borrow-from-nonbanks.md) (Chernenko, Erel & Prilmeier, 2022) finds that bank regulation explains roughly two-thirds of nonbank direct lending. Borrowers with negative EBITDA or leverage above 6x shift to nonbanks and pay roughly 190 bps more than bank loans. That spread creates `ARCC`'s high dividend yield in expansions and drives equity-like drawdowns in credit recessions.
- **Fee drag and hidden equity beta.** [Risk-Adjusting the Returns to Private Debt Funds](../literature/risk-adjusting-private-debt-returns.md) (Erel, Flanagan & Weisbach, 2024) shows private debt earns positive gross abnormal returns, while fees absorb the surplus. Net of fees, private debt alpha disappears once benchmarks include equity risk alongside debt indices. `ARCC`'s `1.06` beta to `SPY` mirrors that finding directly.
- **Liquid credit price discovery.** [Do Credit Default Swaps Still Lead?](../literature/do-credit-default-swaps-still-lead.md) (Gadgil, 2024) documents how pooled liquid credit instruments lead slower-moving bond indices. That lead-lag structure supports using liquid high-yield ETFs (`HYG`) as regime signals for quarterly-marked loan books.

## 6. What the project knows

One existing registered strategy includes `ARCC` inside a multi-fund basket:

- `rights-offering-funds-short` (using `registry/baskets/rights-offering-funds.yaml`) carries a `paper trade` verdict in `backtests/rights-offering-funds-short.json` (`+5.06%/yr`, `2.45%` volatility, `0.334` Sharpe, `-9.05%` max drawdown).

No prior single-ticker strategy or `registry/draws/` research report targeted `ARCC` directly before this study.

## 7. This quarter

### The quarter's news

`scripts/ticker_news.py ARCC` confirms that `gdelt` has no mention of `ARCC`, so news-sentiment ratios are not applicable. Key Q4 2026 events and their market-session reactions follow:

| Session | Event | Return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-10-27 | Q3 2026 earnings, $0.48 Q4 dividend, and $2.6B MFIC merger agreement (before open) | -0.54% | -1.10% |
| 2026-10-28 | Follow-through session after MFIC acquisition announcement | +0.11% | -0.24% |
| 2026-12-15 | Q4 $0.48 ex-dividend date and mid-December ADL CLO securitization 8-K | -2.48% | -1.21% |
| 2026-12-16 | Post-ex-dividend session | +0.23% | -0.87% |

- **Q3 2026 earnings and Q4 dividend (2026-10-27, before open).** `ARCC` reported Core EPS of $0.46 per share and GAAP net income of $0.44 per share ($319 million). NAV per share stood at $19.31 (down $0.04 from Q2 2026), with $29.2 billion in fair-value investments across 636 companies (Form 10-Q, 2026-10-27). The board declared a $0.48 Q4 dividend payable December 29, 2026.
- **MidCap Financial (MFIC) acquisition agreement (2026-10-27, before open).** `ARCC` announced a definitive stock-and-cash merger agreement to acquire MidCap Financial Investment Corporation (`MFIC`) at roughly $2.6 billion enterprise value. Consideration totals $10.88 per share ($1.21 cash from an Ares subsidiary plus $9.67 in `ARCC` stock). The deal expands the combined portfolio above $31 billion and 800 borrowers (Business Wire release, 2026-10-27). Shares dipped `-0.54%` (`-1.10%` less `SPY`) on the announcement day.
- **CLO securitization and ex-dividend adjustment (2026-12-15).** In mid-December 2026, `ARCC` disclosed an $878.8 million consolidated CLO securitization (ADL CLO 1). It issued $595.1 million in third-party floating-rate notes maturing in January 2039 to pay down credit facilities. On `2026-12-15`, shares went ex-dividend for $0.48 and fell `-2.48%` (`-1.21%` less `SPY`).

### Ahead

- **MFIC merger closing (1H 2027).** `ARCC` and `MFIC` target closing in the first half of 2027 after stockholder votes and regulatory approvals, creating merger-arbitrage flow and equity issuance overhang.
- **Q4 2026 earnings and dividend coverage (early February 2027).** Q3 2026 Core EPS ($0.46) sat slightly below the $0.48 quarterly dividend. Investors will watch SOFR resets, non-accruals, and the $1.37 per share taxable-income spillover cushion.

## 8. Ideas

- **Volatility-managed trend filter on `ARCC`.** Source: `docs/tickers/ARCC.md` (`0.464` lag-1 absolute autocorrelation) and Moskowitz, Ooi & Pedersen (2012). Refutation test: monthly 200-day trend gate with 63-day volatility scaling fails to beat buy-and-hold `ARCC` on net Sharpe and max drawdown (`data_through: 2026-12-28`).
- **VIX and yield-curve regime gate on `ARCC`.** Source: `docs/tickers/ARCC.md` (Condition 1 `+0.121%/d` vs Condition 3 `-0.794%/d`) and Chernenko, Erel & Prilmeier (2022). Refutation test: holding `ARCC` only when 21-day `VIXCLS < 22` and `T10Y2Y > 0` fails to clear DSR and StepM (`data_through: 2026-12-28`).
- **Liquid high-yield (`HYG`) lead-lag credit gate.** Source: Chernenko, Erel & Prilmeier (2022) and `docs/literature/do-credit-default-swaps-still-lead.md`. Refutation test: holding `ARCC` only when `HYG` trailing 63-day return is positive fails to improve risk-adjusted return over `ARCC` buy-and-hold (`data_through: 2026-12-28`).
- **Floating-rate credit switch (`ARCC` vs `BKLN`).** Source: `docs/literature/direct-lenders-middle-market.md` and `docs/literature/risk-adjusting-private-debt-returns.md`. Refutation test: monthly top-1 dual-momentum switch between leveraged BDC equity (`ARCC`) and senior syndicated loans (`BKLN`) fails to beat 1/N (`data_through: 2026-12-28`).
- **Cross-sectional BDC peer rotation (`ARCC`, `GBDC`, `HTGC`).** Source: `docs/literature/direct-lenders-middle-market.md` and Antonacci (2014). Refutation test: monthly top-1 dual-momentum rotation among the three registered BDCs fails to beat equal-weighted BDC buy-and-hold (`data_through: 2026-12-28`).
- **Floating-rate credit and long-duration Treasury barbell (`ARCC`, `TLT`).** Source: `docs/tickers/ARCC.md` (`-0.004` correlation with `AGG`) and `docs/literature/risk-adjusting-private-debt-returns.md`. Refutation test: inverse-volatility trend-filtered pairing of `ARCC` and `TLT` fails to pass DSR and StepM over 1/N (`data_through: 2026-12-28`).
- **Private-credit carry and gold barbell (`ARCC`, `GLD`).** Source: `docs/tickers/ARCC.md` (`-0.002` correlation with `GLD`). Refutation test: trend-filtered inverse-volatility pairing of `ARCC` and `GLD` fails to beat 1/N on net Sharpe (`data_through: 2026-12-28`).
- **Five-asset credit-spectrum and safe-haven stack (`ARCC`, `HYG`, `LQD`, `IEF`, `GLD`).** Source: `docs/literature/risk-adjusting-private-debt-returns.md` and Antonacci (2014). Refutation test: monthly top-2 dual-momentum rotation across private credit, public credit, Treasuries, and gold fails to beat 1/N (`data_through: 2026-12-28`).
- **Equity, private-credit, and duration rotation (`ARCC`, `SPY`, `TLT`).** Source: `docs/literature/risk-adjusting-private-debt-returns.md` and `docs/tickers/ARCC.md` (`1.06` SPY beta). Refutation test: monthly top-2 dual-momentum rotation among `ARCC`, `SPY`, and `TLT` fails to beat 1/N after costs (`data_through: 2026-12-28`).
- **Weekly trend-filtered short-term reversal on `ARCC`.** Source: `docs/tickers/ARCC.md` (lag-1 raw autocorrelation `-0.045`, SE `0.013`) and Jegadeesh (1990). Refutation test: buying `ARCC` after negative 5-day returns inside a positive 200-day trend fails to beat buy-and-hold after weekly costs (`data_through: 2026-12-28`).
