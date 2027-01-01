---
ticker: LNG
written: 2026-12-24T01:30:00Z
quarter: 2026Q4
data_through: 2026-12-22
driver: ""
summary: >-
  Cheniere Energy (LNG) is the largest U.S. producer and exporter of liquefied
  natural gas, operating the Sabine Pass and Corpus Christi Gulf Coast terminals
  under long-term take-or-pay contracts. Its 32.7-year daily price history spans a
  near-bankruptcy microcap era, a shale-driven pivot from imports to exports, and
  an investment-grade cash-flow regime with extreme full-sample volatility.
sources:
  - https://www.cheniere.com/
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000003570
  - https://ir.cheniere.com/
  - https://www.nyse.com/quote/XNYS:LNG
---

## 1. What it is

Cheniere Energy, Inc. (`LNG`) is a Houston-based energy infrastructure corporation that produces and exports liquefied natural gas (LNG) from the U.S. Gulf Coast. The company operates two major liquefaction facilities: Sabine Pass LNG in Cameron Parish, Louisiana, and Corpus Christi LNG in San Patricio County, Texas.

Cheniere generates most of its earnings from 20-year Sale and Purchase Agreements (SPAs) with global utilities and energy traders. Under these take-or-pay contracts, buyers pay a fixed liquefaction fee plus a variable charge linked to Henry Hub natural gas (`NG`). Cheniere Marketing sells uncontracted production into spot and medium-term international markets.

The common stock trades on the New York Stock Exchange (`NYSE: LNG`, CUSIP `16411R208`, SEC CIK `0000003570`) during regular U.S. equity hours (09:30 to 16:00 Eastern). Over the 252 trading days ending `2026-12-23`, median daily dollar turnover was \$502.2M at a closing price of \$309.48.

In `open_familyoffice/costs/tax.py`, the tax engine treats `LNG` as a U.S. corporate common equity. U.S. taxable accounts pay short-term ordinary rates on gains held one year or less and long-term capital gains rates above one year. Non-U.S. holders face standard U.S. dividend withholding on Cheniere's quarterly cash dividend.

## 2. Who runs it

**Jack Fusco** serves as Chief Executive Officer and Chairman of the Board. The board hired Fusco from outside in May 2016 as President and CEO after activist pressure from Carl Icahn and founder Charif Souki's departure. The board appointed him Chairman in May 2026 (Cheniere 2026 DEF 14A, April 2026, and May 2026 governance releases).

Before Cheniere, Fusco led Calpine Corporation as CEO from 2008 to 2014 and Executive Chairman from 2014 to 2016. He guided Calpine out of bankruptcy into the largest U.S. natural gas electricity generator. Earlier he served as CEO of Texas Genco and Orion Power Holdings.

**Zach Davis** serves as President and Chief Financial Officer. Davis joined Cheniere in November 2013 in corporate finance and became Executive Vice President and CFO in August 2020. Cheniere promoted him to President and CFO in November 2026 (Cheniere leadership announcements, November 2026). Before Cheniere, Davis worked in energy investment banking and project finance at Credit Suisse and Marathon Capital.

**Board oversight.** Cheniere's 2026 proxy statement (DEF 14A, filed April 7, 2026) lists roughly 80% independent directors, with independent chairs across the Audit, Compensation, and Governance committees. In July 2026, Cheniere added Britt Vitalone to the board, expanding it to ten directors.

**Insider transactions.** Our `sec-insiders` copy for CIK `3570` records 24 Form 4 event dates from January 2025 through `2026-12-22`. On `2025-11-05`, a director bought 5,000 shares on the open market for \$1.04M. In spring 2026, insiders reported open-market sales totaling 4,100 shares (\$1.02M) on `2026-03-03`, 67,678 shares (\$19.72M) on `2026-03-30`, and 29,000 shares (\$8.70M) on `2026-04-01`. No open-market insider purchases or sales appear between May and `2026-12-22`, only routine equity grants and vesting filings.

**Hindsight.** Reading Fusco's and Davis's track records today knows that Corpus Christi Stage 3 finished ahead of schedule. It also knows that `LNG` rose over tenfold from its 2020 low. Management execution is a historical description, not a proven forward edge.

## 3. The data

`registry/tickers/LNG.yaml` registers four data sources:

- `yahoo-finance` (`LNG`): daily OHLCV and dividend-adjusted closes from `1994-04-04` through `2026-12-22` (8,236 bars, zero gaps above 7 days).
- `sec-edgar` (`3570`): point-in-time SEC filing timestamps, including Form 8-K Item 2.02 earnings release dates.
- `sec-xbrl` (`3570`): point-in-time financial statement items (revenue, COGS, operating income, assets, operating cash flow, and long-term debt). FY2025 revenue reached \$19.98B, operating income reached \$9.11B, operating cash flow reached \$5.54B, and Q3 2026 long-term debt stood at \$22.58B.
- `sec-insiders` (`3570`): aggregated daily Form 4 insider transaction records stamped with SEC filing dates.

**Survivorship:** Cheniere survived a 98.89% collapse from 1994 to 2001 and a 97% collapse from 2007 to 2008. Analyzing `LNG` today selects a rare survivor of distressed energy infrastructure.

**What our copy cannot show.** Our store lacks European TTF and Asian JKM natural gas futures, LNG shipping charter rates, and cargo utilization at Sabine Pass and Corpus Christi. Our `sec-xbrl` series provides annual revenue and COGS cleanly but lacks full quarterly gross-profit coverage for older years.

## 4. How it behaves

The profile numbers from `scripts/ticker_profile.py LNG` cover `1994-04-04` to `2026-12-22` (8,236 daily bars, 8,235 returns, longest gap 7 days around `2001-09-11`).

- **Return and risk.** Full-sample annualized return is 8.32% at 94.74% annualized volatility, producing a Sharpe ratio over `DTB3` of 0.45 ± 0.17.
- **Largest loss.** `LNG` fell 98.89% from `1994-04-05` to `2001-11-30` during its early oil-and-gas exploration era and recovered after 1,154 days. A second collapse hit during `2007` to `2008`, when U.S. shale gas made import regasification terminals uneconomic and shares fell from \$41.70 to \$0.90.
- **Structural regimes.** From `2009-01-02` (\$2.86) to its first export cargo on `2016-02-24` (\$31.91), `LNG` re-rated on export permits and Sabine Pass construction. It peaked at \$80.17 before the 2015 oil crash. From its pandemic low on `2020-03-23` (\$28.38) through `2026-12-22`, the stock climbed more than tenfold to \$329.58 as European pipeline losses lifted global LNG demand.
- **Distribution and tails.** Daily returns have extreme positive skew (+12.04), kurtosis of 501.25 (normal = 3), and heavy Hill tail exponents (lower 1.99 ± 0.10, upper 1.70 ± 0.08). Those microcap-era jumps dominate full-sample variance.
- **Autocorrelation.** Against a Bartlett IID standard error of 0.011, lag-1 raw autocorrelation is −0.041 (mild daily reversal). Lags 5 and 21 are near zero (+0.018 and +0.006). Absolute return autocorrelation is strong at lags 1, 5, and 21 (+0.177, +0.149, and +0.109), confirming persistent volatility clustering.
- **Calendar patterns.** Fridays averaged +0.573% ± 0.119% while Mondays averaged −0.122% ± 0.139%. January (+0.615% ± 0.189%) and December (+0.474% ± 0.210%) led monthly means, while September lagged (−0.284% ± 0.173%).
- **Market conditions.** Under `VIXCLS` and `T10Y2Y`, `LNG` performed best in Condition 1 (calm volatility, steep curve, 35.3% of days: +0.339% ± 0.091% mean, 4.887% std). It performed worst in Condition 3 (stressed volatility, flat or inverted curve, 8.8% of days: −0.074% ± 0.316% mean, 8.498% std).
- **Benchmarks and graph.** `LNG` has a low daily correlation to `SPY` (0.183) with a Newey-West beta of 0.92 ± 0.07. It carries a negative beta to `AGG` (−1.02 ± 0.36, correlation −0.084), reflecting inflation and energy-shock sensitivity, and near-zero links to `GLD` (0.015) and `BTC-USD` (0.051). The latest dependency graph holds no usable edge for `LNG` because the ticker is newly registered.

## 5. What drives it

Four economic mechanisms govern Cheniere's equity returns, each anchored in reviewed literature:

- **Take-or-pay contracting.** [Masten and Crocker (1985)](../literature/natural-gas-take-or-pay-contracts.md) show that long-term take-or-pay clauses prevent bilateral hold-up on irreversible natural gas capital. Cheniere's 20-year SPAs lock in fixed liquefaction fees and pass Henry Hub feedstock costs to buyers, decoupling base cash flows from domestic gas gluts.
- **Project finance leverage.** [Esty (2004)](../literature/project-finance-large-projects.md) demonstrates that project-financed energy infrastructure sustains roughly 70% debt through contractual risk allocation. With \$22.58B in long-term debt as of Q3 2026, Cheniere's equity remains sensitive to credit-spread shocks and long-term rate regimes.
- **Oil-to-gas decoupling.** [Ramberg and Parsons (2012)](../literature/oil-natural-gas-weak-tie.md) prove that crude oil and Henry Hub natural gas share only a weak, regime-shifting tie. The shale-era collapse in U.S. gas relative to global crude created the export arbitrage that funded Cheniere's buildout.
- **Partial global gas integration.** [Chiappini, Jégourel, and Raymond (2019)](../literature/global-natural-gas-integration.md) show that LNG trade links regional hubs only when spreads exceed liquefaction and shipping costs. When regional shocks blow out international spreads, Cheniere Marketing captures windfall spot margins above its contracted baseline.
- **Volatility and industry momentum.** [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md) motivate inverse-volatility scaling given `LNG`'s 0.177 lag-1 volatility clustering. [Moskowitz and Grinblatt (1999)](../literature/industry-momentum.md) motivate testing whether `LNG` rotates in step with gas midstream and integrated energy peers.

## 6. What the project knows

Ten pre-registered strategies test `LNG` across commodity divergence, volatility-managed trend, multi-asset rotation, midstream pairs, credit spreads, interest rates, and quarterly profitability:

- `lng-ng-commodity-divergence` (`candidate`): +9.82%/yr, Sharpe +0.479, max drawdown −45.5%, DSR 0.992 (`2001-03-13` to `2026-12-22`).
- `lng-vix-trend-vol-target` (`candidate`): +10.25%/yr, Sharpe +0.453, max drawdown −52.1%, DSR 0.995 (`1995-01-24` to `2026-12-22`).
- `lng-energy-infrastructure-rotation` (`candidate`): +9.16%/yr, Sharpe +0.321, max drawdown −38.3%, DSR 0.995 (`1962-08-02` to `2026-12-23`).
- `lng-midstream-duopoly-spread` (`candidate`): +6.49%/yr, Sharpe +0.299, max drawdown −41.9%, DSR 0.955 (`1994-10-11` to `2026-12-22`).
- `lng-gross-profitability-cycle` (`rejected`): +8.01%/yr, Sharpe +0.354, max drawdown −57.5%, DSR 0.865 (`2017-04-04` to `2026-12-22`). A rerun on 2027-01-01 leaves out a cost of sales that Cheniere stopped filing (#5136). It gives +1.8%/yr and a Sharpe ratio of +0.083.
- `lng-credit-spread-regime` (`rejected`): +9.91%/yr, Sharpe +0.329, max drawdown −22.2%, DSR 0.717 (`2023-12-05` to `2026-12-22`).
- `lng-upstream-producer-divergence` (`rejected`): +6.32%/yr, Sharpe +0.288, max drawdown −47.5%, DSR 0.949 (`1994-10-11` to `2026-12-22`).
- `lng-oil-gas-spread-regime` (`rejected`): +3.89%/yr, Sharpe +0.200, max drawdown −54.0%, DSR 0.845 (`2001-03-13` to `2026-12-22`).
- `lng-rate-regime-filter` (`rejected`): +3.57%/yr, Sharpe +0.136, max drawdown −38.8%, DSR 0.780 (`1994-10-11` to `2026-12-22`).
- `lng-midstream-cointegration-reversion` (`rejected`): +2.28%/yr, Sharpe +0.057, max drawdown −44.6%, DSR 0.627 (`1994-07-12` to `2026-12-22`).

No earlier draw in `registry/draws/` targeted `LNG` prior to its registration in this deep dive.

## 7. This quarter

### The quarter's news

Q4 2026 (`2026-10-01` to `2026-12-22`) featured three material corporate updates:

- **QatarEnergy long-term SPA (October 2026).** Sabine Pass Liquefaction signed a long-term SPA with QatarEnergy for up to 2 mtpa of LNG through 2054 (Cheniere press release, October 2026). One mtpa links to a positive Final Investment Decision on the Sabine Pass Expansion Project.
- **Q3 2026 earnings and guidance raise (`2026-10-29`, before the open).** Cheniere filed Form 8-K Item 2.02 (`sec-edgar/3570`) with Q3 2026 revenue of \$6.17B, Adjusted EBITDA of \$1.90B, and Distributable Cash Flow of \$1.2B. Management raised full-year 2026 EBITDA guidance to \$8.75B–\$9.25B and lifted the quarterly dividend 12% to \$0.625 per share (Cheniere IR, `2026-10-29`). In the `2026-10-29` session, `scripts/ticker_news.py LNG --event 2026-10-29` records a +7.11% return and +7.49% relative to `SPY`.
- **President appointment (November 2026).** Cheniere promoted CFO Zach Davis to President and CFO, reporting to CEO and Chairman Jack Fusco (Cheniere corporate announcement, November 2026).

`scripts/ticker_news.py LNG` reports zero `gdelt` mentions for `LNG` because the ticker is newly registered and has no historical `gdelt` backfill yet.

### Ahead

- **FY2026 annual results (late February 2027).** Cheniere typically files its Form 10-K and Q4 results in late February, issuing initial FY2027 EBITDA and distributable cash flow guidance.
- **Sabine Pass Expansion FID (2027).** FERC issued the Final Environmental Impact Statement in September 2026, and Cheniere secured committed term-loan financing. Investors now await the formal Final Investment Decision on Phase 1.

## 8. Ideas

- **Credit-spread regime filter (`data_through: 2026-12-22`).** Source: [Esty (2004)](../literature/project-finance-large-projects.md) and `BAMLH0A0HYM2`. Hold `LNG` with volatility targeting only when trailing 126-day momentum is positive and high-yield spreads sit below 5.0%. Refuted if risk-adjusted return fails to beat buy-and-hold `LNG` after costs and DSR.
- **Oil-to-gas arbitrage regime (`data_through: 2026-12-22`).** Source: [Ramberg and Parsons (2012)](../literature/oil-natural-gas-weak-tie.md) and [Chiappini et al. (2019)](../literature/global-natural-gas-integration.md). Hold `LNG` when WTI crude (`DCOILWTICO`) outperforms Henry Hub (`NG=F`) over 126 days and `LNG` trends up. Refuted if contracted fees eliminate the equity spread signal.
- **Midstream relative strength versus reversion (`data_through: 2026-12-22`).** Source: [Masten and Crocker (1985)](../literature/natural-gas-take-or-pay-contracts.md) and `WMB`. Compare 126-day momentum leadership against 21-day pairs reversion between `LNG` and `WMB`. Refuted if neither spread clears DSR above 0.95.
- **Volatility-managed trend (`data_through: 2026-12-22`).** Source: [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md) and `VIXCLS`. Combine a 200-day trend filter with `VIXCLS < 30` and a 25% volatility target to cut `LNG`'s 98.89% historical drawdown. Refuted if volatility scaling drags Sharpe below buy-and-hold.
- **Quarterly gross-profitability cycle (`data_through: 2026-12-22`).** Source: [Esty (2004)](../literature/project-finance-large-projects.md) and `sec-xbrl`. Hold `LNG` only when filed `(revenue - cogs) / assets` is positive and rising. Refuted if annual filing lag causes missed rallies or negative excess Sharpe.
