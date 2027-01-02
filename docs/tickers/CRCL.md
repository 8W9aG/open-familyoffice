---
ticker: CRCL
written: 2027-01-01T03:00:00Z
quarter: 2027Q1
data_through: 2026-12-31
driver: ""
summary: >-
  Circle Internet Group (NYSE: CRCL) is the US-listed issuer of the USDC stablecoin, earning
  most of its revenue from short-dated US Treasury reserves while sharing a large fraction
  with Coinbase. Its post-IPO history spans only 396 trading days and pairs 104.77% annual
  volatility with an 84.55% unrecovered drawdown and a 2.61 equity beta to SPY.
sources:
  - https://www.sec.gov/edgar/browse/?CIK=0001876042
  - https://www.bis.org/publ/work1270.htm
  - https://doi.org/10.1016/j.jimonfin.2022.102777
  - https://doi.org/10.3390/fintech3040030
---

## 1. What it is

Circle Internet Group, Inc. (`CRCL`, CIK `0001876042`) is a US financial technology company listed on the New York Stock Exchange. Circle priced its upsized initial public offering at \$31.00 per share on 4 June 2025 and began trading on 5 June 2025 (SEC EDGAR, CIK `0001876042`). The company issues USD Coin (`USDC`) and Euro Coin (`EURC`), operates the Circle Payments Network (CPN), and launched the Arc layer-one blockchain in September 2026.

Circle earns most of its revenue as reserve income on cash and short-dated US Treasuries backing `USDC`. Under its Form S-1 agreement, Coinbase keeps 100% of yield on Coinbase-held `USDC`. Coinbase also splits off-platform reserve income 50/50 with Circle. Distribution payments to Coinbase represented roughly 54% of Circle's reserve income in fiscal 2024.

`CRCL` trades in US dollars on the NYSE during regular US equity hours (09:30 to 16:00 Eastern Time). Liquidity is deep, with 47.19 million shares traded on its IPO day and 8.30 million shares traded on 31 December 2026. As a US C-corporation stock, `CRCL` follows standard corporate equity tax rules in `open_familyoffice/tax.py`. Investors face US long-term capital gains after twelve months or UK CGT, with no K-1 or PFIC reporting.

## 2. Who runs it

- **Jeremy Allaire (Co-Founder, Chairman, and Chief Executive Officer).** Allaire co-founded Circle in 2013 and leads the company as chair and CEO (SEC EDGAR, CIK `0001876042`). Earlier, he co-founded Allaire Corporation and served as Macromedia's chief technology officer before Adobe acquired it. He also founded Brightcove and worked at General Catalyst.
- **Jeremy Fox-Geen (Outgoing Chief Financial Officer).** Fox-Geen joined Circle as CFO in May 2021 after finance roles at iStar, Safehold, McKinsey, PwC, and Citigroup. He guided Circle through its June 2025 IPO. On 25 September 2026, Circle disclosed via Form 8-K that Fox-Geen would step down as CFO effective 31 December 2026.
- **Tamara L. Schulz (Interim Chief Financial Officer).** Schulz serves as Circle's Senior Vice President and Chief Accounting Officer. Circle's board appointed her Interim CFO effective 1 January 2027 (SEC EDGAR, CIK `0001876042`). Her prior career spans more than twenty years across CURO Financial Technologies, Capital One, the US Department of the Treasury, Freddie Mac, and Deloitte & Touche.

Our local store holds no `sec-insiders` Form 4 filings for `CRCL` up to `2026-12-31`. Public SEC filings show routine Rule 10b5-1 sales by executives and directors after the IPO lockup. This report does not compute insider-flow signals from missing local data.

**Hindsight.** Executive biographies written on 1 January 2027 know how each prior company and Circle's post-IPO valuation evolved. A leadership record describes governance and never establishes a trading edge.

## 3. The data

`registry/tickers/CRCL.yaml` records `CRCL` with `yahoo-finance/CRCL` daily OHLCV bars. The series runs from `2025-06-05` to `2026-12-31` (396 trading days, 395 returns, median spacing 1.0 day, and zero gaps longer than seven days). The longest calendar gap is four days across the July 2025 holiday (`2025-07-03` to `2025-07-07`).

Our local copy has important blind spots:

- **Short post-IPO window.** Fewer than two years of daily bars cover only one Federal Reserve rate cycle and one crypto drawdown.
- **No on-chain reserve series.** Our store registers `sec-edgar`, `sec-xbrl`, and `sec-insiders` for CIK `0001876042`, but lacks daily `USDC` circulating supply, daily reserve yields, and Coinbase balance splits.
- **Daily close bars only.** Daily bars hide intraday IPO and earnings swings, such as the 23 June 2025 intraday high of \$298.99 versus its \$263.45 close.

**Survivorship:** `CRCL` enters the sample on its NYSE listing date. It carries no pre-IPO private-market history and no delisted stablecoin-issuer peers.

## 4. How it behaves

From `2025-06-05` to `2026-12-31`, `CRCL` delivered a compound annual return of -33.45% with 104.77% annual volatility and a Sharpe ratio over `DTB3` of 0.07 ± 0.80. Extreme variance drag explains this gap between positive arithmetic Sharpe and steep compound loss. At 104.77% volatility, half-variance drag alone exceeds 54% per year.

After closing at \$83.23 on its IPO day (`2025-06-05`), `CRCL` surged to a peak close of \$263.45 on `2025-06-23`. It then fell 84.55% to a trough close of \$40.71 on `2026-12-16` and ended `2026-12-31` at \$43.89, leaving the drawdown unrecovered. Daily returns show positive skew (1.25) and heavy tails (kurtosis 7.83 versus 3.00 for a normal distribution). The lower Hill tail exponent is 4.29 ± 0.96, while the upper tail exponent is 1.97 ± 0.44, reflecting violent upward spikes and short-squeeze sessions.

Raw return autocorrelation is -0.018 at lag 1, +0.141 at lag 5 (2.82 Bartlett standard errors of 0.050), and -0.030 at lag 21. Absolute return autocorrelation is 0.095 at lag 1 and 0.152 at lag 5, consistent with volatility clustering. Across weekdays, Mondays averaged +1.493% ± 0.694% while Tuesdays averaged -1.741% ± 0.616%. Across calendar months, November averaged -2.069% ± 0.831% (n = 39).

Under `VIXCLS` and `T10Y2Y` conditions, 99.7% of days (n = 394) fell in Condition 2. Those days averaged +0.068% with 6.603% standard deviation. The single Condition 4 high-VIX day returned -8.423%. Benchmark regressions show high systematic risk: `SPY` correlation is 0.354 with a 2.61 ± 0.27 beta. `BTC-USD` correlation is 0.455 with a 1.12 ± 0.14 beta. `GLD` correlation is 0.182 (beta 0.72 ± 0.16), and `AGG` correlation is 0.037 (beta 0.93 ± 1.36). The latest dependency graph records no usable edge for `CRCL`.

## 5. What drives it

Five structural forces drive `CRCL`:

- **Short-term US Treasury yields.** Circle's reserve income scales directly with short-end rates (`DTB3`). Ahmed and Aldasoro (2025) show in [Stablecoins and Safe Asset Prices](../literature/stablecoins-safe-asset-prices.md) that \$3.5 billion of inflows cut 3-month T-bill yields by 2.0 to 3.5 bps. During bill scarcity, that drop doubles to 5.0 to 8.0 bps. Rate cuts compress Circle's net reserve yield even if `USDC` supply holds steady.
- **USDC supply, velocity, and Coinbase revenue share.** Higher circulating `USDC` lifts gross reserve income, but Coinbase captures 100% of yield on Coinbase-held balances and 50% off-platform. Circle's push into CPN and the Arc blockchain aims to diversify away from pure interest-rate spread income.
- **Crypto market beta and ETF flows.** `CRCL` carries a 0.455 correlation and 1.12 beta to `BTC-USD`. Lyons and Viswanath-Natraj (2023) show in [What Keeps Stablecoins Stable?](../literature/what-keeps-stablecoins-stable.md) that stablecoins trade at premiums above \$1.00 during crypto crashes. Even so, `CRCL` equity sells off with speculative crypto risk appetite. See also [Bitcoin ETF Flows and Cointegration](../literature/bitcoin-etf-flows-cointegration.md).
- **Banking-rail and reserve counterparty risk.** Diop, Chevallier, and Sanhaji (2024) study the SVB shock in [Collapse of Silicon Valley Bank and USDC Depegging](../literature/svb-collapse-usdc-depegging.md). Circle's \$3.3 billion SVB exposure triggered `USDC` depegging and cross-token contagion in March 2023.
- **Federal stablecoin regulation.** The US GENIUS Act takes effect in January 2027 and sets federal reserve and licensing rules for stablecoin issuers. This framework can expand bank adoption while lowering barriers for bank-issued rivals.

## 6. What the project knows

This report accompanies the initial onboarding of `CRCL` into the registry. No prior research draws, backtested strategies, or live portfolios used `CRCL` before this cycle.

## 7. This quarter

### The quarter's news

The main corporate event in 2026Q4 was Circle's Q3 2026 earnings release on 4 November 2026 (SEC EDGAR, CIK `0001876042`). Circle reported EPS of \$0.84 versus a \$0.42 consensus estimate and \$865 million in revenue and reserve income (+17% year over year). Net income from continuing operations hit \$226 million, and Adjusted EBITDA reached \$317 million with \$182 million in Arc presale revenue. Average `USDC` circulation stood at \$73.3 billion, while quarterly on-chain transaction volume rose 49% year over year to \$13.9 trillion (79% of stablecoin volume). On `2026-11-04`, `CRCL` gained +1.20% (-0.46% less `SPY`). In the following session (`2026-11-05`), `CRCL` fell -8.72% (-4.31% less `SPY`).

Through December 2026, Circle expanded partnerships on its Arc mainnet (launched 16 September 2026), prepared for its CFO transition to Tamara L. Schulz on 1 January 2027, and highlighted the January 2027 effective date of the GENIUS Act.

`gdelt` coverage for `CRCL` in 2026Q4 is extremely thin: only 2 days recorded mentions (`2026-12-30` with 3 and `2026-12-31` with 2, 5 total, share `-`). Emotion scores across those 5 articles were 1.77 for anger, 1.51 for anticipation, 1.01 for fear, and 3.03 for sadness. Disgust, joy, and surprise each scored 0.00. Because tracking began at quarter-end, these counts cannot support sentiment comparisons against prior quarters.

### Ahead

Several scheduled milestones arrive in 2027Q1:

- **1 January 2027:** Interim CFO Tamara L. Schulz assumes office following Jeremy Fox-Geen's departure on 31 December 2026, while the permanent CFO search continues.
- **January 2027:** The US GENIUS Act federal stablecoin framework takes effect, clarifying bank and corporate `USDC` integration rules.
- **February–March 2027:** Q4 and full-year 2026 earnings release, providing updated `USDC` reserve-yield guidance and Arc/CPN revenue mix.
- **2027H1:** Expected closing of Circle's \$400 million stock acquisition of Singapore-based cross-border payments firm Tazapay (announced 8 September 2026).

## 8. Ideas

- **Treasury-duration barbell to hedge rate-cut sensitivity.** Pair `CRCL` with intermediate or short US Treasuries (`VGIT`, `VGSH`, `GOVT`) using inverse-volatility weights so bond carry and duration gains offset `CRCL`'s rate-cut and variance drag. Source: [Stablecoins and Safe Asset Prices](../literature/stablecoins-safe-asset-prices.md). Refutation test: Sharpe ratio below a 100% Treasury or buy-and-hold `CRCL` benchmark, or `Mkt-RF` beta above 0.20, over `data_through: 2026-12-31`.
- **Market-neutral crypto-issuer pair against Bitcoin ETFs or Coinbase.** Test long/short spreads pairing `CRCL` against `IBIT`, `BITO`, or `COIN` (for example short `CRCL` / long `IBIT` or volatility-scaled pairs) to isolate stablecoin-issuer valuation and variance drag from directional Bitcoin beta. Source: [What Keeps Stablecoins Stable?](../literature/what-keeps-stablecoins-stable.md). Refutation test: negative net Sharpe ratio after NYSE borrow and trading costs, or `Mkt-RF` `R²` above 0.10, over `data_through: 2026-12-31`.
- **Hard-asset and T-bill crisis barbell.** Combine `CRCL` with gold (`GLD`) and short Treasuries (`VGSH`), gating `CRCL` out during high-volatility (`VIX`) or rising-real-yield (`DFII10`) stress regimes. Source: [Collapse of Silicon Valley Bank and USDC Depegging](../literature/svb-collapse-usdc-depegging.md). Refutation test: lower Sharpe ratio or deeper drawdown than an unconditional `GLD`/`VGSH` benchmark over `data_through: 2026-12-31`.
- **Volatility-harvesting / variance-drag cap.** Cap `CRCL` weight via inverse-volatility scaling alongside uncorrelated safe assets (`GLD`, `VGSH`, `VGIT`, `SLV`) to test whether curbing 104.77% volatility eliminates compound decay while keeping equity correlation low. Source: `docs/tickers/CRCL.md` profile numbers. Refutation test: failure to beat the static benchmark on net Sharpe and deflated Sharpe ratio over `data_through: 2026-12-31`.
