---
ticker: PBR
written: 2026-12-23T12:35:00Z
quarter: 2026Q4
data_through: 2026-12-21
driver: ""
summary: >-
  The NYSE American Depositary Receipt for common shares of Petróleo Brasileiro S.A. - Petrobras,
  Brazil's state-controlled integrated oil and gas major. Across 26.4 years of daily history
  (2000 to 2026), total annual return is 10.41% at 49.14% volatility (Sharpe 0.41), driven
  overwhelmingly by dividends rather than price appreciation (14.00x total return vs. 2.29x price).
  A 95.30% peak-to-trough collapse from 2008 to 2016 took 3,680 trading days to recover, and
  shares dropped 13.99% on 2026-10-26 after Brazil's presidential runoff election.
sources:
  - "Registry dataset yahoo-finance, series PBR (daily bars, 2000-08-10 to 2026-12-21), and series EWZ, EEM, XOM, CVX, OXY, DVN, USO, and SPY"
  - "Registry dataset fred, series DCOILWTICO, DEXBZUS, and VIXCLS"
  - "Registry dataset macro-calendar, series wpsr.crude (EIA Weekly Petroleum Status Report, 2011-08-03 to 2026-12)"
  - "Registry dataset cftc-cot, series legacy.CL (CFTC legacy WTI crude positioning)"
  - https://www.sec.gov/edgar/browse/?CIK=0001119639
  - https://www.investidorpetrobras.com.br/en/
  - "Driesprong, G., Jacobsen, B., & Maat, B. (2008). Striking oil: Another puzzle? Journal of Financial Economics, 89(2), 307-327."
  - "Pástor, Ľ., & Veronesi, P. (2013). Political uncertainty and risk premia. Journal of Financial Economics, 110(3), 520-545."
  - "Shleifer, A., & Vishny, R. W. (1994). Politicians and firms. Quarterly Journal of Economics, 109(4), 995-1025."
  - "Gorton, G. B., Hayashi, F., & Rouwenhorst, K. G. (2013). The fundamentals of commodity futures returns. Review of Finance, 17(1), 35-105."
  - "Moskowitz, T. J., & Grinblatt, M. (1999). Do industries explain momentum? Journal of Finance, 54(4), 1249-1290."
  - "Gatev, E., Goetzmann, W. N., & Rouwenhorst, K. G. (2006). Pairs trading: Performance of a relative-value arbitrage rule. Review of Financial Studies, 19(3), 797-827."
  - "Moreira, A., & Muir, T. (2017). Volatility-managed portfolios. Journal of Finance, 72(4), 1611-1644."
---

## 1. What it is

`PBR` is the NYSE-listed American Depositary Receipt representing two common voting shares of Petróleo Brasileiro S.A. - Petrobras (`registry/tickers/PBR.yaml`). Petrobras operates from Rio de Janeiro, Brazil. It operates across ultra-deepwater offshore oil and gas production, domestic refining, logistics, and power.

**Business and ownership structure.** The Brazilian federal government holds majority voting control over Petrobras. Private domestic and international investors hold the remaining common and preferred shares. Petrobras's core asset is Brazil's ultra-deepwater pre-salt reservoirs in the Santos and Campos basins, led by Búzios and Tupi. Pre-salt wells deliver low lifting costs and high output. In 2026, total production ran near 3.1 to 3.2 million barrels of oil equivalent per day, with crude near 2.9 million barrels per day.

**Capital allocation and dividends.** Under its 2027–2031 Strategic Plan, management approved $122 billion in five-year capital expenditure. Roughly 70% to 75% goes to Exploration and Production, with 60% of upstream spend targeting pre-salt fields. Management targets $55 billion to $60 billion in ordinary dividends over 2027–2031 alongside periodic extraordinary payouts. Dividends drive most long-run `PBR` wealth. From 2000-08-10 to 2026-12-21, `PBR` price (`Close`) grew 2.29-fold (+3.20%/yr), while dividend-adjusted total return (`Adj Close`) grew 14.00-fold (+10.53%/yr). Between 2021-01-01 and 2026-12-21, price rose 1.47-fold while total return rose 5.15-fold.

**Trading, costs, and tax.** `PBR` trades on the NYSE from 09:30 to 16:00 Eastern with high daily volume. Daily volume typically runs 13 to 35 million shares and spikes above 100 million during political shocks. `registry/tickers/PBR.yaml` has no custom SEC spread override, so the backtester applies its default equity cost model. Foreign investors must account for Brazilian dividend and interest-on-equity (JCP) withholding rules alongside domestic tax under `open_familyoffice/costs/tax.py`.

## 2. Who runs it

**Chief Executive Officer: Magda Chambriard.** Chambriard is a chemical and reservoir engineer who spent 22 years at Petrobras. She led Brazil's National Agency of Petroleum, Natural Gas and Biofuels (ANP) from 2012 to 2016. President Luiz Inácio Lula da Silva nominated her in May 2024 to replace Jean Paul Prates. The board then appointed her CEO (Petrobras releases, 2024–2026).

**Governance and state control.** Because the federal government controls a majority of voting shares, administrations routinely replace Petrobras CEOs after elections or fuel-pricing disputes. Recent CEOs include Pedro Parente (2016–2018), Roberto Castello Branco (2019–2021), and Joaquim Silva e Luna (2021–2022). Later CEOs include Caio Paes de Andrade (2022), Jean Paul Prates (2023–2024), and Magda Chambriard (2024–present). When the government replaced Castello Branco on 2021-02-22, `PBR` fell 21.00% in one session.

**Regulatory and legal history.** Between 2014 and 2018, Brazil's Operation Car Wash (Lava Jato) investigation uncovered systemic procurement corruption at Petrobras. Petrobras wrote down billions in assets and suspended dividends. In 2018, it paid $2.95 billion to settle a U.S. investor class action and $853 million under U.S. and Brazilian FCPA resolutions.

**Insider trades.** Petrobras is a foreign private issuer (SEC CIK `1119639`). It was exempt from Section 16 Form 4 reporting until the Holding Foreign Insiders Accountable Act took effect in 2026. Only 12 sparse Form 4 rows exist in `sec-insiders` since April 2026. **Hindsight.** Past corruption settlements, CEO changes, and pre-salt turnarounds describe history and never establish a trading edge.

## 3. The data

`registry/tickers/PBR.yaml` registers `PBR` with four datasets:

- `yahoo-finance` (`PBR`): 6,630 daily OHLCV and dividend-adjusted bars from 2000-08-10 (NYSE ADR IPO) to 2026-12-21. There are zero gaps above 7 days (longest 7 days, 2001-09-10 to 2001-09-17).
- `sec-edgar` (`1119639`): 6 event rows from 2008-06-02 to 2026-09-25.
- `sec-xbrl` (`1119639`): US-GAAP fundamental tags covering FY2007 to FY2010 before Petrobras adopted IFRS.
- `sec-insiders` (`1119639`): 12 Form 4 rows from 2026-04-06 to 2026-12-02.

**Data faults and gaps.**

- **Post-2010 IFRS XBRL gap:** Petrobras files Form 20-F and Form 6-K reports under IFRS (SEC CIK `1119639`). `sec-xbrl` maps US-GAAP tags and stops after FY2010, so post-2010 fundamentals are absent.
- **Dividend adjustment sensitivity:** Large ordinary and extraordinary dividends create steep gaps between `Close` and `Adj Close`. Backtests rely on Yahoo Finance's total-return adjustment, which assumes immediate reinvestment at zero withholding tax.
- **Bad-tick flags:** Extreme political and oil-crash sessions (-30.99% on 2020-03-09, +30.27% on 2008-10-13) trigger automated bad-tick warnings in the backtest harness. Those bars are genuine exchange prints.
- **Missing data (`wanted`):** Point-in-time IFRS Form 20-F/6-K financials (EBITDA, lifting cost, net debt, dividend declarations) are absent. Brent crude (`BZ=F`), domestic fuel-parity spreads, and pre-registration `gdelt` mentions are also missing.

## 4. How it behaves

From `scripts/ticker_profile.py PBR` (`2000-08-10` to `2026-12-21`, 6,630 bars, 6,629 returns):

- **Return and risk:** Annualized total return is 10.41% at 49.14% annualized volatility, yielding a Sharpe ratio over DTB3 of 0.41 ± 0.19.
- **Drawdown and regimes:** The largest loss was 95.30% from 2008-05-21 ($75.19 close) to 2016-02-11 ($2.90 close). That collapse spanned the financial crisis, fuel subsidies, Lava Jato, and the oil crash. Total-return recovery took 3,680 trading days. Four regimes define `PBR`: 2000–2008 (+1,356.4%, 42.6% vol), 2008–2016 (-95.3%, 56.2% vol), 2016–2020 (+51.6%, 54.7% vol, -75.3% DD), and 2020–2026 (+1,250.1%, 43.9% vol, -40.6% DD).
- **Distribution and tails:** Daily returns have near-zero skew (-0.03) and heavy fat tails, with kurtosis of 11.64 (normal = 3). Hill tail exponents sit at 2.61 ± 0.14 (lower) and 2.69 ± 0.15 (upper). Worst days include 2020-03-09 (-30.99%), 2008-10-15 (-23.07%), and 2021-02-22 (-21.00%). Best days include 2008-10-13 (+30.27%) and 2007-11-08 (+25.91%, Tupi discovery).
- **Autocorrelation:** Raw daily return autocorrelation is negligible (lag 1: 0.006, lag 5: 0.020, lag 21: 0.001, Bartlett SE 0.012). Absolute return autocorrelation is high (lag 1: 0.232, lag 5: 0.234, lag 21: 0.148), showing persistent volatility clustering.
- **Calendar and elections:** Wednesdays (+0.235%, SE 0.083%) and Tuesdays (+0.153%) led by weekday, while Mondays (-0.081%) lagged. April (+0.313%) led by month, while September (-0.069%) lagged. In Brazilian presidential election years (2002–2026), annualized mean daily return averaged +15.4% versus +24.7% in non-election years.
- **Macro regimes (`VIXCLS`, `T10Y2Y`):** Calm normal-curve Condition 2 averaged +0.176% per day (SE 0.056%, 42.4% of days), and Condition 1 averaged +0.079% (41.0%). High-VIX Condition 3 averaged -0.300% per day (4.3%), and Condition 4 averaged -0.054% (12.4%) at 3.831% daily std.
- **Benchmarks and peers:** Against `SPY`, `PBR` has daily correlation 0.504 and Newey-West beta 1.29 ± 0.06 (`AGG` 0.011, `GLD` 0.162, `BTC-USD` 0.108). Across peers, Brazil dominates oil. Full-sample daily correlation is +0.801 with `EWZ`, +0.632 with `EEM`, +0.580 with `CVX`, +0.550 with `DVN`, +0.547 with `XOM`, +0.538 with `OXY`, +0.488 with `USO`, -0.450 with `DEXBZUS`, and +0.368 with `DCOILWTICO`. In 2023–2026, `SPY` correlation fell to 0.192 while `EWZ` stayed at 0.619, `DEXBZUS` at -0.406, and `DCOILWTICO` at 0.407.
- **Dependency graph:** `scripts/ticker_profile.py PBR` reports no usable edge in the latest build.

## 5. What drives it

- **State ownership and governance bargaining:** Shleifer and Vishny (1994) (`../literature/politicians-and-firms.md`) show why politicians extract non-commercial goals from state-owned firms. Commercial reforms remain reversible without privatization. This explains `PBR`'s valuation discount to `XOM` and `CVX` and its sharp election swings.
- **State-dependent political risk premia:** Pástor and Veronesi (2013) (`../literature/political-uncertainty-risk-premia.md`) show that political uncertainty commands a larger risk premium in weak macro regimes. It also raises volatility and cross-stock correlation. In `PBR`, sovereign stress transmits through `EWZ` (+0.801) and `DEXBZUS` (-0.450).
- **Crude oil transmission and underreaction:** Driesprong, Jacobsen, and Maat (2008) (`../literature/striking-oil-equity-predictability.md`) document lagged equity responses to crude oil changes. Their result motivates testing `DCOILWTICO` trend and momentum signals on `PBR`.
- **Physical oil inventories vs. trader positioning:** Gorton, Hayashi, and Rouwenhorst (2013) (`../literature/commodity-futures-fundamentals.md`) link commodity risk premia to physical inventories (`WPSR-CRUDE`) while rejecting CFTC trader positioning (`COT-CL`).
- **Volatility management and cross-sectional rotation:** Moreira and Muir (2017) (`../literature/volatility-managed-portfolios.md`), Moskowitz and Grinblatt (1999) (`../literature/industry-momentum.md`), and Gatev et al. (2006) (`../literature/pairs-trading.md`) motivate volatility scaling, rotation, and `PBR`–`XOM` spreads.

## 6. What the project knows

We registered `PBR` alongside ten pre-registered weekly strategies tested through `2026-12-21`. Buy-and-hold `PBR` compounded at +9.51%/yr (Sharpe +0.392, max drawdown -95.4%) over 2000–2026 and +4.01%/yr (Sharpe +0.298, max drawdown -90.5%) over 2011–2026. All ten rules were **rejected**. Stepping into Treasury bills forfeited `PBR`'s dividend-heavy total return while overnight political gaps still hit open positions. Every rule failed DSR and exposure-null tests (`p >= 0.52`), though relative governance momentum and FX gating cut drawdowns sharply:

- `pbr-integrated-majors-spread` (`rejected`, DSR 0.908): +5.01%/yr, Sharpe +0.260, max drawdown -45.6% vs. -95.4%.
- `pbr-brl-fx-regime` (`rejected`, DSR 0.838): +3.81%/yr, Sharpe +0.193, max drawdown -50.2% vs. -95.4%.
- `pbr-vix-trend-vol-target` (`rejected`, DSR 0.808): +3.42%/yr, Sharpe +0.172, max drawdown -69.1% vs. -95.4%.
- `pbr-eia-inventory-tightness` (`rejected`, DSR 0.722): +2.93%/yr, Sharpe +0.151, max drawdown -42.0% vs. -90.5% (2011–2026).
- `pbr-wti-oil-lead-lag` (`rejected`, DSR 0.712): +2.22%/yr, Sharpe +0.109, max drawdown -76.2% vs. -95.4%.
- `pbr-cot-crude-positioning` (`rejected`, DSR 0.560): +1.27%/yr, Sharpe +0.030, max drawdown -62.9% vs. -95.4%.
- `pbr-ewz-brazil-beta-spread` (`rejected`, DSR 0.540): +1.08%/yr, Sharpe +0.020, max drawdown -36.6% vs. -95.4%.
- `pbr-wti-crude-trend` (`rejected`, DSR 0.392): -0.47%/yr, Sharpe -0.054, max drawdown -65.6% vs. -95.4%.
- `pbr-energy-majors-rotation` (`rejected`, DSR 0.260): +1.71%/yr, Sharpe -0.080, max drawdown -70.9% vs. -75.3% (1/N across `PBR`, `XOM`, `CVX`, `OXY`, `DVN`, 1962–2026).
- `pbr-xom-cointegration-reversion` (`rejected`, DSR 0.179): -1.75%/yr, Sharpe -0.180, max drawdown -72.1% vs. -95.4%.

No prior explore draws targeted `PBR`, and no portfolio currently holds `PBR`.

## 7. This quarter

### The quarter's news

From `2026-10-01` to `2026-12-21` (57 trading sessions), Brazil's presidential runoff election dominated `PBR` price action.

- **2026-10-26 (post-election selloff):** On Sunday, 2026-10-25, President Luiz Inácio Lula da Silva won a fourth term over challenger Flávio Bolsonaro. That result overturned market positioning for a pro-privatization shift. On 2026-10-26, `PBR` closed down **-13.99%** (**-14.70%** relative to `SPY` per `scripts/ticker_news.py PBR --event 2026-10-26`) on 102.6 million shares. Shares fell from $26.16 (`Adj Close` $25.51, an all-time total-return high) to $22.50. They then slid to $15.14 on 2026-12-16 (-40.6% peak-to-trough) before ending at $16.41 on 2026-12-21 after going ex-dividend on 2026-12-09.
- **2027–2031 Strategic Plan:** Management approved a $122 billion five-year capital plan (+12% vs. the prior plan). It also targets $55 billion to $60 billion in ordinary dividends.
- **GDELT news coverage:** `scripts/ticker_news.py PBR` reports no `gdelt` mention series for `PBR` yet. `PBR` was newly registered with aliases `petrobras` and `petroleo brasileiro`.

### Ahead

From `2026-12-21` through `2027-03-31`:

- **Presidential inauguration and board appointments (January 2027):** Lula's fourth term begins January 1, 2027. Investors will watch for changes to Petrobras's board, domestic fuel-pricing formula, or extraordinary dividend policy.
- **FY2026 full-year results and Form 20-F (February–March 2027):** Full-year 2026 IFRS earnings will test Búzios and pre-salt output growth. Investors will watch whether volume offsets the $122 billion capex plan.
- **Crude oil and BRL path:** With 2023–2026 correlations of +0.407 to `DCOILWTICO` and -0.406 to `DEXBZUS`, crude and fiscal credibility remain key swing factors.

## 8. Ideas

- **Quarterly dividend-capture and hold sleeve:** Hold `PBR` continuously with a volatility-scaled cap rather than binary cash exits. Binary exits forfeit dividend yield. Source: Boudoukh et al. (2007) (`../literature/payout-yield-asset-pricing.md`). Refuted if continuous volatility scaling fails to beat buy-and-hold `PBR` on net Sharpe (`data_through: 2026-12-21`).
- **Dollar-neutral PBR vs. XOM/CVX governance spread:** Pair long `PBR` against short `XOM` when `PBR` outperforms over 63 days. This captures governance re-ratings while hedging crude beta. Source: Shleifer and Vishny (1994) (`../literature/politicians-and-firms.md`). Refuted if borrow costs and election gaps erase net Sharpe (`data_through: 2026-12-21`).
- **Brent crude and crack-spread conditioning:** Replace WTI (`DCOILWTICO`) with Brent crude (`BZ=F`), which prices Petrobras's offshore exports directly. Source: Driesprong, Jacobsen, and Maat (2008) (`../literature/striking-oil-equity-predictability.md`). Refuted if Brent trend fails DSR (`data_through: 2026-12-21`).
- **Brazilian sovereign spread filter:** Add Brazil 5-year CDS or EMBI sovereign spreads to gate `PBR` exposure before FX crises peak. Source: Pástor and Veronesi (2013) (`../literature/political-uncertainty-risk-premia.md`). Refuted if sovereign-spread gating fails to beat `pbr-brl-fx-regime` (`data_through: 2026-12-21`).
- **IFRS Form 20-F free-cash-flow yield filter:** Ingest point-in-time IFRS financials to condition `PBR` on net-debt-to-EBITDA and free-cash-flow yield. Source: Gorton, Hayashi, and Rouwenhorst (2013) (`../literature/commodity-futures-fundamentals.md`). Refuted if fundamental gating fails DSR (`data_through: 2026-12-21`).
