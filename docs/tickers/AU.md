---
ticker: AU
written: 2026-12-27T09:30:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  AngloGold Ashanti plc (AU) is a global gold producer listed on the NYSE with 28 years of
  daily price history showing 6.67% annual return, 49.77% annual volatility, a 90.13%
  drawdown from 2006 to 2015, and a 1.73 beta to GLD with only 0.195 correlation to SPY.
  Our daily Yahoo Finance series lacks mine-level production, all-in sustaining cost (AISC),
  and sovereign-royalty data, so any strategy built on AU tests price, gold-ratio, and
  macro-regime rules rather than mine-level fundamentals.
sources:
  - https://www.anglogoldashanti.com/investors/reports/
  - https://www.anglogoldashanti.com/company/leadership/
  - https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001973832
  - https://doi.org/10.1111/0022-1082.00042
  - https://doi.org/10.3905/jai.2012.14.4.026
  - https://doi.org/10.3905/jpm.2021.1.274
---

## 1. What it is

AngloGold Ashanti plc (`AU`) is a global gold mining company registered in the United Kingdom. Its corporate headquarters sit in Denver, Colorado, with its registered office in London. Following its September 2023 redomicile from South Africa, its ordinary shares trade primarily on the NYSE under `AU` (CIK `1973832`, SIC `1040`). It files annual reports on Form 20-F and current reports on Form 6-K under IFRS as a foreign private issuer.

The company operates mines in Africa (Geita in Tanzania, Obuasi and Iduapriem in Ghana, Siguiri in Guinea, and Sukari in Egypt). It also runs Sunrise Dam and Tropicana in Australia, plus Cuiabá, Serra Grande, Cerro Vanguardia, and Nevada's Beatty District. Full-year 2026 guidance is 2.80 million to 3.17 million ounces of gold at all-in sustaining costs (AISC) of \$1,780 to \$1,990 per ounce.

`AU` trades on the NYSE during regular U.S. equity hours (09:30 to 16:00 Eastern Time). On `2026-12-24`, `AU` closed at \$76.19. Over the trailing 252 trading days, median daily volume was 2.49 million shares (\$238.25 million median daily dollar volume). `registry/tickers/AU.yaml` carries no custom `spread:` override, so backtests apply the default NYSE equity cost model in `open_familyoffice/costs/costs.py`.

Under `open_familyoffice/tax.py`, `AU` is a standard corporate equity. Capital gains follow the short-term and long-term capital-gains rules of each tax regime (U.S., UK, and Australia). Because AngloGold Ashanti plc is a UK-resident company, the UK levies no dividend withholding tax on ordinary dividends. U.S. and Australian investors still face domestic dividend tax.

## 2. Who runs it

Executive leadership and the board chair as of December 2026 come from the 2025 Form 20-F (filed 26 March 2026) and company leadership disclosures:

- **Alberto Calderon (Chief Executive Officer and Executive Director).** Hired from outside in September 2021. He previously led Orica (mining explosives), Cerrejón Coal, and Ecopetrol, and served as Group Executive and Chief Commercial Officer at BHP Group plc. He also held earlier roles at the IMF and the Colombian government. Under his tenure, AngloGold Ashanti redomiciled to the United Kingdom, moved its primary listing to the NYSE in September 2023, and acquired Centamin (Sukari mine).
- **Gillian Doran (Chief Financial Officer and Executive Director).** Hired from outside in September 2023. Before joining AngloGold Ashanti, she held senior finance and operational leadership roles at Rio Tinto and Alcoa across multi-jurisdictional mining assets.
- **Jochen Tilk (Chair of the Board, Independent Non-Executive Director).** Joined the board in January 2019 and succeeded Maria Ramos as Chair effective 28 May 2024. He previously served as President and CEO of PotashCorp, Executive Chair of Nutrien Inc. after the PotashCorp-Agrium merger, and spent 25 years at Inmet Mining Corporation including five years as President and CEO.

No restatements, SEC enforcement actions, or regulatory disqualifications appear for these officers in the 2025 Form 20-F or 2026 Form 6-K filings.

In our `sec-insiders` dataset for CIK `1973832`, five aggregate Form 4 rows cover `2026-05-12` through `2026-12-04`. Those filings record zero open-market purchases and 19,422 shares sold (\$1.49 million aggregate value across `2026-05-20`, `2026-11-25`, and `2026-12-04`) by directors and officers. Form 4 records before May 2026 do not appear here because the predecessor South African ADR used CIK `1067928`. Foreign private issuers also had a Section 16 exemption until the 2026 foreign-issuer Form 4 transition.

**Hindsight.** Today we know how each executive's earlier jobs at BHP, Rio Tinto, PotashCorp, and AngloGold Ashanti turned out. They describe governance and operating context, not a trading edge.

## 3. The data

`registry/tickers/AU.yaml` registers four sources:

- `yahoo-finance` (`AU`): daily OHLCV, splits, and dividends from `1998-08-05` to `2026-12-24` (7,142 bars, 7,141 returns). Median spacing is 1.0 day, with zero gaps longer than 7 days (longest gap: 7 days across the 2001-09-11 NYSE closure). Yahoo Finance joins the pre-September 2023 NYSE ADR series (`AngloGold Ashanti Limited`) onto the post-September 2023 UK plc ordinary shares (`AngloGold Ashanti plc`).
- `sec-edgar` (`1973832`): SEC filing metadata for AngloGold Ashanti plc (1 aggregate row in our local pull from `2023-05-19`, reflecting the new UK plc CIK).
- `sec-xbrl` (`1973832`): IFRS XBRL facts for CIK `1973832`, limited to the post-2023 entity.
- `sec-insiders` (`1973832`): Form 4 insider transaction aggregates, covering five dates from `2026-05-12` to `2026-12-04`.

**Survivorship:** `AU` is a surviving senior gold producer that survived the 2011–2015 gold bear market and completed a 2023 redomicile. Single-stock backtests on `AU` do not capture delisted or bankrupt gold miners from the same era.

Our store does not hold mine-level quarterly production, realized AISC per ounce, reserve grades, local-currency cost splits (ZAR, AUD, BRL, GHS), or sovereign royalty schedules. Better data for fundamental gold-miner strategies (`wanted:`) would include point-in-time quarterly AISC, proven and probable reserves, hedge-book delta disclosures, and jurisdictional production weights.

## 4. How it behaves

The profile numbers (`scripts/ticker_profile.py AU`, `data_through: 2026-12-24`) show a high-volatility, positively skewed, low-equity-beta commodity producer:

- **Return and risk:** Over `1998-08-05` to `2026-12-24`, `AU` compounded at 6.67% per year with 49.77% annual volatility, producing a Sharpe ratio over `DTB3` of 0.33 ± 0.19.
- **Drawdown and recovery:** Its largest drawdown was 90.13% from `2006-01-31` to `2015-08-05`, spanning the 2008 financial crisis and the 2011–2015 gold bear market. Full total-return recovery took 3,600 trading days (over 14 years).
- **Distribution and tails:** Daily returns have positive skew (+0.64) and heavy kurtosis (11.84 versus 3 for normal). Hill tail exponents are symmetric (lower 3.02 ± 0.16, upper 3.09 ± 0.16). Positive skew is rare among individual equities and mirrors gold's sharp upside rallies.
- **Autocorrelation and volatility clustering:** Raw daily autocorrelation is slightly negative at lags 1 (-0.018), 5 (-0.024), and 21 (-0.020). Absolute return autocorrelation is strong (0.150 at lag 1, 0.173 at lag 5, 0.136 at lag 21), confirming persistent volatility regimes.
- **Calendar patterns:** Friday (+0.181% ± 0.084%) and Wednesday (+0.137% ± 0.085%) lead weekday means. Monday is flat (-0.021% ± 0.086%). January (+0.241% ± 0.121%), November (+0.174% ± 0.160%), and December (+0.144% ± 0.120%) lead by month. June (-0.078%) and October (-0.068%) lag, all within two standard errors.
- **Macro conditions (`VIXCLS`, `T10Y2Y`):** In calm, normal-curve markets (Condition 1, 40.3% of days), `AU` averaged -0.024% per day (SE 0.054%, period std 2.881%). In elevated-volatility regimes (Condition 2, 39.6% of days), `AU` averaged +0.162% per day (SE 0.060%, std 3.176%). In Condition 4 (13.4% of days), it averaged +0.132% per day (SE 0.121%, std 3.748%).
- **Benchmarks:** Across 5,559 overlapping days with `GLD`, `AU` has a 0.629 correlation and a Newey-West beta of 1.73 ± 0.06. Against `SPY` (7,141 days), correlation is only 0.195 and beta is 0.50 ± 0.07. Against `AGG` (5,847 days), correlation is 0.184 and beta is 1.78 ± 0.22, reflecting real-rate duration sensitivity. Against `BTC-USD` (2,876 days), correlation is 0.115 and beta is 0.10 ± 0.02.
- **Dependency graph:** No usable edge appears in the latest build because `AU` is newly registered.

## 5. What drives it

Three economic mechanisms drive `AU`:

1. **Operating leverage to gold prices.** In [gold-mining-stock-price-exposure.md](../literature/gold-mining-stock-price-exposure.md), Tufano (1998) shows North American gold miners average a 2.21 gold beta (median 2.09). Fixed mining costs amplify gold moves into net margins. `AU`'s realized 1.73 beta to `GLD` sits directly in this range, moderated by unhedged revenue, cost inflation, and low net debt.
2. **Inverted volatility asymmetry in gold.** In [asymmetric-volatility-gold.md](../literature/asymmetric-volatility-gold.md), Baur (2012) finds that positive gold return shocks raise volatility more than negative shocks, reversing the equity leverage effect. For `AU`, upside gold spikes create positive daily skew (+0.64), while equity-market crashes still create sharp downside volatility.
3. **Inflation regimes, real yields, and currency costs.** In [best-strategies-inflationary-times.md](../literature/best-strategies-inflationary-times.md), Neville, Draaisma, Funnell, Harvey, and Van Hemert (2021) study inflation surges. Gold and broad commodities earn strong positive real returns while passive stocks (-7% real) and bonds (-8% real) lose ground. Trend-following captures these regimes without relying on hindsight CPI peaks. Falling 10-year TIPS real yields (`DFII10`) and a weaker U.S. dollar (`DXY`) lift dollar gold prices. Meanwhile, local energy, labor, and royalty inflation across Africa, Australia, and Latin America compress AISC margins.

## 6. What the project knows

`AU` is newly onboarded in this cycle, so no prior strategies, portfolios, or draws in `registry/draws/` targeted `AU` before `2026-12-27`. Related gold research in the project includes `GLD` (`GLD.md`) and `commodity-etf-vol-target-hourly` (`#3342`), which the harness rejected after volatility targeting cut exposure during gold rallies.

## 7. This quarter

### The quarter's news

In 2026 through `2026-12-24`, `AU` posted a -6.62% year-to-date total return and an -18.16% Q4 total return. After peaking at \$128.26 on `2026-03-02`, the stock fell to a 2026 low of \$72.43 on `2026-11-20` before closing at \$76.19 on `2026-12-24`. AngloGold Ashanti paid \$4.32 per share in dividends across four ex-dividend dates in 2026 (\$1.73 on `2026-03-13`, \$1.16 on `2026-05-29`, \$0.72 on `2026-08-21`, and \$0.71 on `2026-11-27`).

The quarter's primary company event was the Q3 2026 earnings release filed on Form 6-K on `2026-11-05` before the NYSE open (session: `2026-11-05`). AngloGold Ashanti reported \$722 million in Q3 free cash flow, roughly \$1.26 billion in net cash, and a \$361 million (\$0.71/share) interim dividend. It also reaffirmed FY2026 production (2.80–3.17 million ounces) and AISC (\$1,780–\$1,990/oz) guidance. Management noted a temporary safety stoppage at Sukari and progress in Nevada's Beatty Gold District. It also highlighted the \$2 billion share buyback approved in July 2026.

From `scripts/ticker_news.py AU --event 2026-11-05`:

- On `2026-11-05`, `AU` returned +0.74%, outperforming `SPY` by +5.15% in the same session.
- `gdelt` has no mention series for `AU` yet (`gdelt/AU@hourly` returned no bars), so GDELT quarterly mention counts and emotion scores are not applicable in this quarter.

### Ahead

- **Full-year 2026 results and final dividend:** Scheduled for mid-February 2027, including audited FY2026 production, AISC, final Q4 dividend declaration, and FY2027 guidance.
- **2026 Form 20-F:** Expected in late March 2027, updating mineral reserves, Beatty District feasibility milestones, and share repurchase execution.
- **Macro catalysts:** Federal Reserve rate decisions, 10-year TIPS real-yield (`DFII10`) moves, and U.S. dollar (`DXY`) swings directly move gold and `AU`'s operating margins.

## 8. Ideas

- **Trend-following with volatility management (`AU` alone):** Test whether a trend filter with inverse-volatility sizing reduces `AU`'s 90.13% drawdown while keeping gold-bull upside. Source: [asymmetric-volatility-gold.md](../literature/asymmetric-volatility-gold.md) and `docs/tickers/AU.md`. Refutation test: net Sharpe below buy-and-hold `AU` or failure on `StepM` / Deflated Sharpe Ratio. `data_through: 2026-12-24`.
- **Miner-versus-bullion dual rotation (`AU` vs `GLD`):** Rotate between `AU` and `GLD` by relative momentum with a trend gate to beat 1/N `AU`/`GLD`. Source: [gold-mining-stock-price-exposure.md](../literature/gold-mining-stock-price-exposure.md). Refutation test: net Sharpe below 1/N `AU`/`GLD` or negative FF5+Mom alpha. `data_through: 2026-12-24`.
- **Gold-miner versus broad-equity barbell (`AU` vs `SPY`):** Exploit `AU`'s 0.195 correlation to `SPY` via a trend-gated or inverse-volatility rotation between `AU` and `SPY`. Source: `docs/tickers/AU.md` Section 4. Refutation test: net Sharpe below 1/N `AU`/`SPY` or higher max drawdown than `SPY`. `data_through: 2026-12-24`.
- **Real-yield regime gate (`DFII10`):** Hold `AU` only when 10-year TIPS real yields (`DFII10`) are falling or trend-confirming, testing whether macro real-rate filtering avoids multi-year bear markets like 2011–2015. Source: [best-strategies-inflationary-times.md](../literature/best-strategies-inflationary-times.md). Refutation test: net Sharpe below buy-and-hold `AU` or failure in post-2015 out-of-sample split. `data_through: 2026-12-24`.
- **Short-term mean reversion falsification (`AU` alone):** Test whether buying dips on `AU` works given its -0.018 lag-1 autocorrelation, or whether bear markets break dip-buying. Source: `docs/tickers/AU.md` Section 4. Refutation test: negative or sub-benchmark Sharpe ratio after costs. `data_through: 2026-12-24`.
