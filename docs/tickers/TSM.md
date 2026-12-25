---
ticker: TSM
written: 2026-12-25T13:45:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  The NYSE American Depositary Receipt of Taiwan Semiconductor Manufacturing Company
  Limited, representing five ordinary shares listed in Taipei. Our store holds 7,348
  daily bars from 1997-10-09 through 2026-12-24, with 17.50% annual return, 43.67%
  volatility, and an 84.63% drawdown that took fifteen years to recover. Registering
  TSMC in 2026 carries survivorship hindsight and describes history rather than proving
  an edge.
sources:
  - https://www.interactivebrokers.com/en/pricing/commissions-stocks.php
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001046179&type=20-F
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001046179&type=6-K
  - https://investor.tsmc.com/english/quarterly-results
  - https://investor.tsmc.com/english/monthly-revenue
  - https://www.tsmc.com/english/aboutTSMC/executive_management
---

## 1. What it is

`TSM` is the NYSE-listed American Depositary Receipt of Taiwan Semiconductor Manufacturing Company Limited (`registry/tickers/TSM.yaml`). Each American Depositary Share represents five ordinary shares traded on the Taiwan Stock Exchange under code `2330` (Form 20-F, `https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001046179&type=20-F`). TSMC is the world's largest dedicated pure-play semiconductor foundry.

**Business and scale.** TSMC manufactures integrated circuits for fabless customers including `AAPL`, `NVDA`, `AMD`, and `AVGO`. In Q3 2026 (reported 2026-10-15), consolidated revenue reached US$46.72 billion (NT$1,494.24 billion), up 41.2% year over year (`https://investor.tsmc.com/english/quarterly-results`). Gross margin hit 66.4%, operating margin hit 58.7%, and net income rose 68.7% to NT$763.06 billion. Advanced nodes at 7nm and below generated 79% of wafer revenue (3nm at 33%, 5nm at 28%, 7nm at 10%, and 2nm ramping to 8%). Through November 2026, eleven-month revenue reached NT$5,047.52 billion (`https://investor.tsmc.com/english/monthly-revenue`). Management set 2026 capital expenditure between US$60 billion and US$64 billion to fund Taiwan, Arizona, Japan, and Europe fabs.

**Venue, hours and costs.** Regular NYSE trading runs from 09:30 to 16:00 Eastern Time. Over the last 252 bars through 2026-12-24, median daily volume reached 12.46 million ADSs, or roughly $4.73 billion. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), orders pay $0.005 per share with a $1.00 minimum. At the 2026-12-24 close of $348.11, $0.005 equals 0.14 basis points. The registry uses the default equity spread and 0.20% annual borrow fee.

**Tax (`open_familyoffice/costs/tax.py`).** Gains follow standard US-listed equity rules across each regime:

- **US (2026):** first in, first out, with the wash-sale rule and long-term rates after 12 months.
- **UK (2026/27):** same-day, 30-day, then Section 104 pooling, with a GBP 3,000 exemption.
- **Australia (2026-27):** first in, first out, with a 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains count as taxable income.
- **UAE (2026):** no personal tax on capital gains.
- **Dividends:** TSMC pays quarterly cash dividends in New Taiwan dollars. The depositary bank converts them to US dollars after Taiwan withholding tax and ADR fees.

## 2. Who runs it

Governance and executive biographies below draw on TSMC's Form 20-F filings and official executive management disclosures (`https://www.tsmc.com/english/aboutTSMC/executive_management`).

- **C.C. Wei, Chairman and Chief Executive Officer.** Wei became CEO in June 2018 when founder Morris Chang retired and Mark Liu became Chairman. The board elected Wei Chairman and CEO in June 2024 following Liu's retirement. He joined TSMC in 1998 as Vice President and served as Co-COO and Co-CEO from 2012 to 2018. Earlier, he held engineering and leadership roles at Texas Instruments, STMicroelectronics, and Chartered Semiconductor. He holds a PhD in electrical engineering from Yale University. Public filings record no enforcement actions or restatements tied to his tenure.
- **Wendell Huang, Senior Vice President and Chief Financial Officer.** Huang became Vice President and CFO in September 2019 and earned promotion to Senior Vice President in February 2024. He joined TSMC in 1999 after serving as Vice President of Corporate Finance at ING Barings and holds an MBA from Cornell University. Public filings record no restatements or enforcement actions tied to his tenure.
- **Form 4 insider trades (`sec-insiders`).** As a foreign private issuer filing Form 20-F and Form 6-K, TSMC's officers are exempt from US Section 16 Form 4 reporting. Our local `sec-insiders` store therefore holds no Form 4 transactions for `TSM`.

**Hindsight.** Reading Wei's record in December 2026 knows how the 3nm and 2nm AI foundry ramps unfolded. Executive history is context, never a trading edge.

## 3. The data

The primary price source is `yahoo-finance`, symbol `TSM`, holding 7,348 daily bars from 1997-10-09 through 2026-12-24 (`registry/tickers/TSM.yaml`). Three SEC datasets (`sec-edgar`, `sec-xbrl`, `sec-insiders`) link to CIK `1046179`.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily USD ADR bars, adjusted for splits and dividends | No Taipei `2330` local prices, no ADR premium series |
| `sec-edgar` | Form 20-F and 6-K filing events | Foreign private issuer filings differ from US 10-Q/8-K |
| `sec-xbrl` | IFRS annual fundamentals as filed | Annual 20-F cadence, TWD reporting currency |
| `sec-insiders` | Form 4 insider table | Empty because foreign private issuers are exempt |

- **Gaps:** No gap exceeds 7 days. The longest runs from 2001-09-10 to 2001-09-17 during the US exchange closure.
- **Dividends and splits:** Yahoo's adjusted close reflects TSMC's historical stock dividends and quarterly cash dividends.
- **ADR premium blindness:** `TSM` trades in New York while its underlying shares (`2330`) trade in Taipei. Our store lacks `2330` and `USDTWD`, so it cannot measure the live ADR premium or arbitrage spread.
- **Survivorship:** Adding `TSM` in 2026 selects the clear global foundry winner with full hindsight.

**What our copy cannot show, and better sources:**

- **Taipei ordinary share prices (`2330.TW`) and `USDTWD` FX** (free, high): needed to track ADR premia and overnight Taiwan-to-US transmission.
- **Monthly TWD revenue filings (Form 6-K around the 10th of each month)** (SEC EDGAR, free, high): TSMC publishes monthly sales far ahead of quarterly earnings.
- **Historical bid-ask quotes and options implied volatility** (paid, medium): needed to price geopolitical tail hedges accurately.

## 4. How it behaves

These figures come from `scripts/ticker_profile.py TSM` through 2026-12-24. They describe history and test no hypothesis.

- **Return and risk:** `TSM` compounded at 17.50% per year with 43.67% annualized volatility. Its Sharpe ratio over three-month Treasury bills (`DTB3`) was 0.54 ± 0.19.
- **Largest loss:** The ADR fell 84.63% from 2000-02-03 to 2002-10-09 and needed 3,775 trading days—roughly fifteen years—to recover.
- **Shape:** Unlike most large equities, `TSM` shows positive daily skew (+0.58) with 8.97 kurtosis. Hill tail exponents are 3.08 ± 0.16 for losses and 2.41 ± 0.13 for gains, showing a heavier right tail than left tail.
- **Autocorrelation:** Raw daily returns show negative lag-1 autocorrelation (−0.038 against Bartlett SE 0.012) and flat lags 5 and 21 (−0.007 and −0.023). Absolute returns cluster strongly at lags 1, 5, and 21 (0.261, 0.241, and 0.195).
- **Calendar:** Tuesday (+0.217% ± 0.073%) and Wednesday (+0.192% ± 0.068%) post the highest daily means, while Monday posts the lowest (−0.072% ± 0.074%). January (+0.361% ± 0.127%) leads all months, while September (−0.085% ± 0.110%) trails. Extremes across 17 calendar bins can occur by chance.
- **Market conditions:** `open_familyoffice/evaluation/conditions.py` classifies regimes from VIX and the 10-year minus 2-year Treasury spread. Daily means were +0.098% in condition 1 (std 2.31%) and +0.114% in condition 2 (std 2.38%). Condition 3 averaged +0.237% (std 4.04%), and condition 4 averaged +0.013% ± 0.122% (std 3.91%).
- **Benchmarks:** Correlation with `SPY` is 0.570 with a Newey-West beta of 1.28 ± 0.04. Correlations are −0.060 with `AGG` (beta −0.40 ± 0.15), 0.105 with `GLD`, and 0.169 with `BTC-USD`.
- **Dependency graph:** The latest build contains no edge for `TSM` because it joins the registry in this PR.

**The largest moves.** The table records major historical extremes alongside recent 2025–2026 shocks.

| Date | TSM | Context at the time |
| --- | ---: | --- |
| 2002-07-25 | −18.49% | Dot-com telecom and semiconductor trough |
| 2001-09-17 | −16.73% | Reopening after 11 September attacks |
| 2000-09-21 | −15.69% | Dot-com semiconductor sell-off |
| 2020-03-16 | −14.03% | Covid-19 global liquidity shock |
| 2025-01-27 | −13.33% | DeepSeek AI compute-efficiency sell-off |
| 2000-10-19 | +22.74% | Dot-com bear-market rally |
| 2008-10-28 | +21.07% | Financial-crisis rebound |
| 2025-04-03 | −7.64% | US reciprocal tariff announcement sell-off |
| 2025-04-09 | +12.29% | Broad tariff-pause rebound |
| 2026-11-05 | −10.78% | Q4 2026 AI semiconductor volatility |
| 2026-11-20 | −9.48% | Late-November chip drawdown |
| 2026-11-23 | +14.08% | Sharp rebound from November sell-off |

Through 2026-12-24, `TSM` gained +15.81% year to date but fell −23.45% in 2026Q4 from its 2026-10-05 high of $485.80 to $348.11 (2026 low $316.50 on 2026-03-30).

## 5. What drives it

1. **Leading-edge foundry monopoly.** TSMC supplies the vast majority of global 3nm and 2nm logic wafers, giving it 66.4% gross margins and 79% advanced-node revenue share in Q3 2026.
2. **AI and HPC capital cycle.** Demand from `NVDA`, `AAPL`, `AMD`, and `AVGO` pushed eleven-month 2026 revenue past NT$5 trillion (+63.5% YoY in November 2026), while 2026 capex reached $60B–$64B.
3. **Taiwan Strait and seismic concentration.** Core R&D and leading-edge volume manufacturing sit in Taiwan, creating fat-tailed geopolitical and earthquake risk. Overseas fabs in Arizona, Japan, and Europe only partially offset it.
4. **Overseas margin dilution.** Management guided for 3% to 4% gross-margin dilution from overseas fab ramps starting into 2027.
5. **US ADR location-of-trade dynamics.** NYSE trading ties `TSM` closely to US semiconductor ETFs (`SMH`, `SOXX`) and `SPY` (beta 1.28), amplifying US risk-on and risk-off swings.

**Literature.** Reviews in `docs/literature/` relevant to `TSM`:

- [Input Specificity and the Propagation of Idiosyncratic Shocks in Production Networks](../literature/input-specificity-production-networks.md): Barrot and Sauvagnat (2016) on specialized supplier shocks.
- [Why Are Foreign Firms Listed in the U.S. Worth More?](../literature/foreign-firms-us-cross-listing.md): Doidge, Karolyi, and Stulz (2004) on US ADR valuation premia.
- [The Network Origins of Aggregate Fluctuations](../literature/network-origins-aggregate-fluctuations.md): Acemoglu et al. (2012) on hub-supplier systemic risk.
- [How Are Stock Prices Affected by the Location of Trade?](../literature/location-of-trade-twin-stocks.md): Froot and Dabora (1999) on twin-share co-movement.
- [Multi-Market Trading and Arbitrage](../literature/adr-multi-market-arbitrage.md): limits to cross-market ADR arbitrage.
- [Chip War](../literature/chip-war.md): historical semiconductor supply-chain concentration in Taiwan.
- [Semiconductor Learning Spillovers](../literature/semiconductor-learning-spillovers.md): learning-curve economics in wafer fabrication.
- [Measuring Geopolitical Risk](../literature/measuring-geopolitical-risk.md): geopolitical risk indices and asset returns.
- [Economic Links and Predictable Returns](../literature/economic-links-predictable-returns.md): customer-supplier return predictability.

## 6. What the project knows

`TSM` joins the registry in this PR, so no earlier strategies or draws traded it. Ten dedicated `tsm-*` strategies ran through 2026-12-24, yielding seven candidates and three rejections.

| Strategy | Start | Net return a year | Net Sharpe | Benchmark Sharpe | Max drawdown | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `tsm-nvda-foundry-fabless-switch` | 1998 | +10.60% | +0.619 | +0.750 | −51.95% | candidate |
| `tsm-aapl-foundry-integrator-switch` | 1981 | +10.22% | +0.496 | +0.510 | −38.74% | candidate |
| `tsm-spy-foundry-market-switch` | 1993 | +8.44% | +0.493 | +0.586 | −36.29% | candidate |
| `tsm-gld-foundry-gold-barbell` | 1998 | +6.06% | +0.348 | +0.539 | −39.87% | candidate |
| `tsm-vix-vol-managed-trend` | 1998 | +5.95% | +0.330 | +0.608 | −30.10% | candidate |
| `tsm-asml-foundry-lithography-switch` | 1996 | +5.95% | +0.323 | +0.664 | −42.54% | candidate |
| `tsm-silicon-stack-winner-take-all` | 1981 | +8.28% | +0.323 | +0.538 | −58.85% | candidate |
| `tsm-smh-foundry-sector-switch` | 1998 | +5.39% | +0.308 | +0.570 | −51.03% | **rejected** |
| `tsm-tlt-foundry-duration-switch` | 1998 | +3.02% | +0.137 | +0.488 | −42.86% | **rejected** |
| `tsm-post-drop-reversion` | 1998 | +2.01% | −0.005 | +0.608 | −16.98% | **rejected** |

- **Sole StepM pass:** `tsm-aapl-foundry-integrator-switch` was the only rule to pass `StepM`, cutting drawdown by 42.7 percentage points while nearly matching 1/N Sharpe.
- **Sole out-of-sample winner:** `tsm-nvda-foundry-fabless-switch` posted the highest Sharpe (+0.619) and beat 1/N out of sample (+0.994 vs +0.923 after 2004).
- **Lowest candidate drawdown:** `tsm-vix-vol-managed-trend` capped drawdown at −30.10% (54.5 points below buy-and-hold) but missed high-volatility surges.

## 7. This quarter

### The quarter's news

From 2026-10-01 through 2026-12-24, four dated sessions carried TSMC's primary earnings and monthly-revenue disclosures. Session returns come from `scripts/ticker_news.py TSM`.

- **2026-10-15 (before US open) — Q3 2026 earnings (Form 6-K, TSMC IR):** TSMC reported record revenue of US$46.72 billion (+41.2% YoY) and 66.4% gross margin. Two-nanometer wafers reached 8% of revenue, and Q4 guidance hit US$52.3B–$54.3B. Management also noted 3%–4% overseas margin dilution into 2027. On **2026-10-15**, `TSM` fell −1.80% (−2.09% versus `SPY`).
- **2026-11-10 (before US open) — October 2026 monthly revenue (Form 6-K, TSMC IR):** TSMC posted an all-time monthly record of NT$586.89 billion (+59.7% YoY, +14.7% MoM). On **2026-11-10**, `TSM` rose +2.02% (+2.39% versus `SPY`).
- **2026-12-10 (before US open) — November 2026 monthly revenue (Form 6-K, TSMC IR):** Revenue reached NT$561.91 billion (+63.5% YoY), lifting eleven-month sales past NT$5 trillion. On **2026-12-10**, `TSM` dropped −4.72% (−1.79% versus `SPY`), then rebounded +2.07% (+1.81% versus `SPY`) on **2026-12-11**.

| Session | Event | Return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-10-15 | Q3 2026 earnings release | −1.80% | −2.09% |
| 2026-11-10 | October 2026 monthly revenue record | +2.02% | +2.39% |
| 2026-12-10 | November 2026 monthly revenue release | −4.72% | −1.79% |
| 2026-12-11 | Follow-through session | +2.07% | +1.81% |

**News volume and emotions (`gdelt`).** `gdelt` has no series for `TSM` yet because this PR registers the ticker for the first time. Sentiment analysis is therefore not applicable until the hourly tick populates `gdelt/TSM@hourly`.

### Ahead

Known events from 2026-12-25 through 2027Q1 (2027-03-31):

- **2027-01-08 — December 2026 monthly revenue release (`investor.tsmc.com`):** Completes Q4 2026 revenue against the US$52.3B–$54.3B guidance range.
- **2027-01-14 — Q4 2026 earnings release and conference call (`investor.tsmc.com`):** Markets will focus on 2027 capital expenditure guidance, 2nm ramp margins, and Arizona fab timelines.
- **2027-02-10 and 2027-03-10 — January and February 2027 monthly revenue reports:** Regular Form 6-K disclosures around the 10th of each month.
- **Company risk:** Geopolitical tension in the Taiwan Strait, US semiconductor tariff policy, and customer concentration in AI accelerators remain the primary structural risks.

## 8. Ideas

None of these ideas is evidence of an edge. Each follows history through `2026-12-24`, so any test counts as a trial and splits at `data_through`.

- **Pair `TSM` with orthogonal non-silicon hedges (`GLD`, `TLT`, `SPY`) in monthly dual-momentum switches.** Because `TSM` suffered an 84.63% fifteen-year drawdown and carries 43.67% volatility, rotating into gold or broad equities below the 200-day trend may cut crash exposure sharply. Source: section 4 drawdown and `docs/literature/network-origins-aggregate-fluctuations.md`. Refuted if net Sharpe and drawdown fail to improve over 1/N after costs and tax. `data_through: 2026-12-24`.
- **Rotate across the leading-edge silicon stack (`TSM`, `ASML`, `NVDA`, `AVGO`, `AMD`).** Value shifts periodically between EUV equipment (`ASML`), foundry capacity (`TSM`), and fabless AI designers (`NVDA`, `AVGO`, `AMD`). Source: `docs/literature/input-specificity-production-networks.md` and `docs/literature/economic-links-predictable-returns.md`. Refuted if monthly momentum rotation fails to beat 1/N after costs and tax or fails StepM. `data_through: 2026-12-24`.
- **Test short-term dip reversion on `TSM` against its negative lag-1 autocorrelation.** `TSM` shows −0.038 lag-1 return autocorrelation and +0.58 positive skew, unlike negatively skewed US mega-caps. Source: section 4 autocorrelation and `docs/literature/weekly-reversal-lehmann.md`. Refuted if weekly dip-buying after 5% drops fails to beat Treasury bills after costs. `data_through: 2026-12-24`.
- **Track the NYSE `TSM` versus Taipei `2330.TW` ADR premium once local Taiwan shares join the store.** Extreme ADR premia may mean-revert when US retail momentum cools. Source: `docs/literature/location-of-trade-twin-stocks.md` and `docs/literature/adr-multi-market-arbitrage.md`. Refuted if high-premium conditioning fails to predict lower forward `TSM` excess returns net of FX and costs. `data_through: 2026-12-24`.
