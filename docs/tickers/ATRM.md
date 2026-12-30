---
ticker: ATRM
written: 2026-12-30T11:15:00Z
quarter: 2026Q4
data_through: 2019-10-07
driver: ""
summary: >-
  ATRM Holdings, Inc. was a Minnesota microcap that moved from semiconductor test equipment
  into modular buildings before Digirad Corporation acquired it on 2019-09-10. Our copy holds
  daily Alpha Vantage bars through 2019-10-07 without merger consideration, and the stock's
  797 basis-point spread and 99.95% loss make it a historical record only.
sources:
  - https://www.sec.gov/Archives/edgar/data/908598/000114036119016524/form8k.htm
  - https://www.sec.gov/Archives/edgar/data/908598/000114036119016528/form1512b.htm
  - https://www.sec.gov/Archives/edgar/data/908598/000162828019008385/q4201810k.htm
  - https://www.sec.gov/Archives/edgar/data/908598/000092189519001730/form8k09663002_06042019.htm
  - https://www.sec.gov/Archives/edgar/data/908598/000092189519001177/form8k09663002_04252019.htm
  - https://www.sec.gov/Archives/edgar/data/908598/000092189519001449/form409663002ebe_05142019.xml
  - https://www.sec.gov/Archives/edgar/data/908598/000092189519001452/form409663002koc_05142019.xml
  - https://www.sec.gov/Archives/edgar/data/908598/000092189519001448/form409663002cla_05142019.xml
  - https://www.sec.gov/Archives/edgar/data/908598/000114036119016614/form4.xml
  - https://www.sec.gov/Archives/edgar/data/908598/000114036119016616/form4.xml
  - https://www.sec.gov/files/litigation/admin/2017/34-80038.pdf
  - https://www.sec.gov/files/litigation/admin/2020/ia-5449.pdf
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - https://www.alphavantage.co/documentation/#dailyadj
  - https://www.sec.gov/search-filings
  - "Registry dataset alpha-vantage-prices, series ATRM (daily adjusted closes, 1999-11-01 to 2019-10-07)"
  - "Registry dataset sec-edgar, symbol 908598 (ATRM Holdings, Inc. filings)"
  - registry/tickers/ATRM.yaml
  - open_familyoffice/costs/tax.py
---

## 1. What it is

`ATRM` was the common stock of **ATRM Holdings, Inc.** (SEC CIK `0000908598`, Minnesota corporation, SIC `2452`), based in Oakdale, Minnesota. From February 1995 to December 2014, the company operated as **Aetrium Incorporated** and made semiconductor test handlers. It then shifted into modular buildings through its wholly owned unit KBS Builders, Inc. (SEC EDGAR submissions and Form 8-K, 2019-04-26).

**Merger and deregistration.** On 2019-09-06, shareholders approved the 2019-07-03 merger agreement with **Digirad Corporation**. The vote was `1,464,438` common shares for, `12,608` against, and `2,505` abstaining, plus `615,054` Series B preferred shares for and `0` against. Digirad completed the merger on 2019-09-10, making ATRM a wholly owned unit. The merger cancelled each ATRM common share in exchange for `0.03` shares of Digirad Series A perpetual preferred stock. Each ATRM Series B preferred share converted into `2.5` shares of Digirad Series A preferred stock (Form 8-K, 2019-09-11). On 2019-09-11, ATRM filed Form 15-12B to end Section 12(g) registration and suspend reporting, with one holder of record left.

**Venue, hours, liquidity, and costs.** Before cancellation, `ATRM` traded in US dollars on **OTC Markets** (`registry/tickers/ATRM.yaml`, `regulated: true`) from 09:30 to 16:00 Eastern Time. Liquidity stayed very thin. The registry sets a spread of `797.01` basis points (`7.97%`) from SEC market data since 2013-01-01 (`registry/tickers/ATRM.yaml`). Active rules face very high trading costs.

**Tax** (`open_familyoffice/costs/tax.py`). These are the project's models, not advice, for historical US common stock holdings:

- **US (2026):** short-term gains (one year or less) pay ordinary income rates, and long-term gains pay capital gains rates.
- **UK (2026/27):** net gains above the GBP 3,000 exemption pay the `24%` default capital gains rate. Recorded verdicts use this regime.
- **Australia (2026-27):** gains match first in, first out, with a `50%` discount after 12 months.
- **New Zealand (2026-27):** the default profile taxes gains at `33%`.
- **UAE (2026):** no personal income or capital gains tax.

## 2. Who runs it

`ATRM` has no active public officers or board. The Digirad merger removed all directors on 2019-09-10 (Form 8-K, 2019-09-11). The FY2018 Form 10-K (2019-06-26) and 2019 Form 8-K filings list the final leadership:

- **Daniel M. Koch — President, Chief Executive Officer, Director, and Principal Financial Officer.** The board appointed Koch President, CEO, and director in November 2013 after his internal rise at Aetrium. He served as VP of worldwide sales (1991 to 2010) and VP of marketing (from October 2012). Between those roles, he worked at Delta Design – Rasco (2010 to 2012). Earlier, he led sales at Summation, Inc. and Micro Component Technology, Inc. (FY2018 Form 10-K, 2019-06-26). On 2019-05-31, the board named him principal financial officer after CFO Stephen Clark resigned (Form 8-K, 2019-06-04). EDGAR Form 4 filings record `10,000`-share awards on 2018-12-12 (filed 2019-05-14) and 2019-09-06, and a merger disposition of `53,510` shares on 2019-09-10 (filed 2019-09-12).
- **Stephen A. Clark — Chief Financial Officer, Treasurer, and Secretary (until May 2019).** ATRM hired Clark from outside as Interim CFO in June 2016 and permanent CFO in September 2016. He resigned on 2019-05-31 with no disclosed disagreement (Form 8-K, 2019-06-04). He led accounting at Leaf River Energy Center (2013 to 2014). Earlier, he directed finance at Long Island Power Authority (2002 to 2013). He began his career at PricewaterhouseCoopers from 1990 to 2000 (FY2018 Form 10-K, 2019-06-26). A Form 4 filed 2019-05-14 records a `10,000`-share award on 2018-12-12.
- **Jeffrey E. Eberwein — Chairman of the Board.** Eberwein joined the board in January 2013 and became Chairman in November 2013 as the activist investor leading ATRM's shift. He founded Lone Star Value Management, LLC (LSVM) in January 2013, and ATRM acquired LSVM in April 2019. Earlier, he managed portfolios at Soros Fund Management (2009 to 2011) and Viking Global Investors (2005 to 2008). He also chaired Digirad Corporation from February 2013 and became CEO of Hudson Global Inc. in April 2018. Previously, he chaired Novation Companies, Crossroads Systems, and Ameri Holdings (FY2018 Form 10-K, 2019-06-26). Before the merger, he directly held `17.4%` of ATRM common stock and `2.7%` of Digirad. His funds also held `597,139` ATRM Series B preferred shares (Form 8-K, 2019-04-26). EDGAR Form 4 filings record `10,000`-share awards on 2018-12-12 (filed 2019-05-14) and 2019-09-06. They also record merger dispositions of `445,012` and `3,005` shares on 2019-09-10 (filed 2019-09-12).
- **Other directors.** Mark C. Hood (VP of Operations at Globalscape, formerly EVP at Crossroads Systems) and Rodney E. Schwatken (former CEO and CFO of Novation Companies) served until the 2019-09-10 merger (FY2018 Form 10-K, 2019-06-26).

**Accounting issues and SEC orders.** ATRM filed its FY2017 Form 10-K late on 2019-04-30 and dismissed auditor Boulay PLLP on 2019-04-01. Management disclosed material weaknesses in internal control at KBS Builders for 2015 and 2016 (Form 8-K, 2019-04-26). Separately, the SEC issued two settled cease-and-desist orders against Eberwein and LSVM. On 2017-02-14, the SEC cited late Schedule 13D and Section 16 filings during 2012–2014 activist campaigns and fined Eberwein `$90,000` and LSVM `$120,000` (Release No. 34-80038). On 2020-02-24, the SEC cited 21 undisclosed interfund cross trades and principal trades and fined LSVM `$100,000` (Release No. IA-5449).

**Project insider data.** Our `sec-insiders` dataset holds no series for `ATRM`. This report reads the Form 4 filings directly from SEC EDGAR.

**Hindsight.** This governance record uses full knowledge of the 2019 merger and the 2020 SEC order. Management history describes past events and never proves a tradable edge.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | Daily adjusted closes, `1999-11-01` to `2019-10-07` (`5,006` bars) | Runs past the 2019-09-10 merger, omits merger consideration, unknown survivorship |
| `sec-edgar` | Filings for CIK `908598` through Form 15 on `2019-09-11` | No analyst consensus or merger consideration prices |
| `gdelt` | Nothing | No series for `ATRM` |
| `sec-insiders` | Nothing | No series for `ATRM` |

- **History and gaps:** `5,006` bars and `5,005` returns from `1999-11-01` to `2019-10-07`. Median spacing is `1.0` day, with zero gaps over `7` days (longest `7` days, `2001-09-10` to `2001-09-17`).
- **Post-merger stale bars:** Digirad cancelled ATRM common stock on `2019-09-10`, and ATRM filed Form 15 on `2019-09-11`. Yet `alpha-vantage-prices` still prints bars through `2019-10-07`. Backtests should close positions at the `sec-edgar` merger date instead of reading stale vendor bars.
- **No delisting return:** `alpha-vantage-prices` records only the last quoted close (`registry/datasets/alpha-vantage-prices.yaml`). It omits the value of the `0.03` Digirad Series A preferred shares per ATRM share.
- **Survivorship:** `alpha-vantage-prices` has `survivorship: unknown`, and licensing limits the site to derived results (`publish: derived`).
- **Constant spread:** The registry applies `797.01` bps from 2013-01-01 across the full series. That single figure may understate OTC distress spreads or overstate spreads from the earlier semiconductor era.

**What our copy cannot show, and better sources:**

- **CRSP or OTC Markets quote and delisting data** (CRSP or OTC Markets Group, paid, high impact): adds historical bid-ask quotes, volume, and merger delisting returns.
- **Expanded `sec-insiders` coverage** (SEC EDGAR, free, low impact): adds historical microcap Form 4 and Schedule 13D records to the local store.

## 4. How it behaves

All figures come from `scripts/ticker_profile.py ATRM`, spanning `1999-11-01` to `2019-10-07` (`5,006` bars, `5,005` returns):

- **Return and risk:** compound annual return is `-24.70%` at `171.80%` annual volatility. The arithmetic Sharpe ratio over `DTB3` is `0.45 ± 0.22`. Extreme positive daily outliers lift the arithmetic mean while volatility drag destroys capital.
- **Largest loss:** `99.95%` from `2000-03-07` to `2018-06-20`, unrecovered. The `2000-03-07` high marks the dot-com semiconductor peak for Aetrium Incorporated. The long fall reflects legacy business decline, the 2013 modular-building pivot, and ongoing losses.
- **Distribution:** skew is `+10.29` and excess kurtosis is `224.91` (normal = `3`). Hill tail exponents are `2.04 ± 0.13` (lower) and `1.68 ± 0.11` (upper). An upper exponent below `2` means variance is unstable, so standard errors understate uncertainty.
- **Autocorrelation (Bartlett IID SE `0.014`):** lag-1 raw autocorrelation is `-0.175` (absolute `0.162`), matching bid-ask bounce in an illiquid ~8%-spread OTC stock. Raw autocorrelation is `+0.050` at lag `5` (absolute `0.126`) and `+0.052` at lag `21` (absolute `0.081`).
- **Day of week:** Friday leads (`+1.201% ± 0.344%`, `n = 1,002`) and Monday trails (`-0.517% ± 0.395%`, `n = 941`). Tuesday averages `+0.567% ± 0.412%`, Wednesday `+0.153% ± 0.283%`, and Thursday `+0.124% ± 0.256%`.
- **Month of year:** July (`+0.982% ± 0.956%`) and September (`+0.914% ± 0.813%`) lead, while October (`-0.138% ± 0.358%`) is the sole negative month. Wide standard errors swamp these differences.
- **Market conditions (`VIXCLS` and `T10Y2Y`):** condition 1 (`49.9%`, `n = 2,496`) averages `+0.209% ± 0.157%` (std `7.854%`). Condition 2 (`28.6%`, `n = 1,430`) averages `+0.684% ± 0.430%` (std `16.250%`). Condition 3 (`5.6%`, `n = 282`) averages `-0.075% ± 0.537%` (std `9.026%`). Condition 4 (`15.9%`, `n = 797`) averages `+0.130% ± 0.230%` (std `6.504%`).
- **Correlations and betas:** `SPY` correlation is `0.074` with beta `0.67 ± 0.10` (`n = 5,005`). `AGG` correlation is `-0.010` with beta `-0.38 ± 0.41` (`n = 4,024`). `GLD` correlation is `0.007` with beta `0.07 ± 0.13` (`n = 3,736`). `BTC-USD` correlation is `0.008` with beta `0.04 ± 0.18` (`n = 1,053`).
- **Dependency graph:** no usable edge in the latest build.

## 5. What drives it

1. **Microcap illiquidity and bid-ask bounce.** A `797.01` bps spread and `-0.175` lag-1 autocorrelation mean microstructure noise dominates daily prices. Hou, Xue and Zhang (2020) show that microcaps drive many published anomalies that fail under value weights ([Replicating Anomalies](../literature/replicating-anomalies.md)). Novy-Marx and Velikov (2016) show that effective spreads wipe out high-turnover anomalies ([A Taxonomy of Anomalies and Their Trading Costs](../literature/trading-costs-anomalies.md)). Abdi and Ranaldo (2017) estimate spreads from daily bars ([CHL Spread](../literature/abdi-ranaldo-chl-spread.md)).
2. **OTC market segmentation.** Ang, Shtauber and Tetlock (2013) document lower institutional ownership, wider spreads, and distinct returns in OTC stocks (literature issue `#4985`).
3. **Activist restructuring and related-party governance.** ATRM's 2013–2019 shift into modular buildings and related-party merger into Digirad reflect microcap activist control. Brav, Jiang, Partnoy and Thomas (2008) study hedge-fund activism and target performance (open literature issue `#2619`).
4. **Merger-arbitrage and special-situation consideration.** In its final year (`2018-09` to `2019-09`), ATRM traded toward `0.03` Digirad Series A preferred shares. Mitchell and Pulvino (2001) study risk-arbitrage crash exposure ([Merger Arbitrage Risk](../literature/merger-arbitrage-risk.md)). Greenblatt (1997) covers merger securities and restructurings ([You Can Be a Stock Market Genius](../literature/stock-market-genius.md)).

## 6. What the project knows

- **Strategies and portfolios:** No registered strategy or portfolio trades or reads `ATRM`.
- **Earlier draws:** `draw-1230110131` is the first draw to select `ATRM`. No prior experiment used this ticker.

## 7. This quarter

### The quarter's news

From `2026-10-01` to `2026-12-30`, `ATRM` had **no corporate events, filings, or trading sessions**. Digirad cancelled ATRM common stock on `2019-09-10` (Form 8-K, 2019-09-11), and ATRM filed Form 15-12B on `2019-09-11`.

**Sentiment:** Not applicable. Running `scripts/ticker_news.py ATRM` shows that `gdelt` has no mention of this ticker.

### Ahead

From `2026-12-30` through `2027-03-31`, `ATRM` has **no scheduled corporate actions, earnings releases, rebalances, or SEC filings**. The ticker stays permanently inactive as a historical delisted-equity record.

## 8. Ideas

Because Digirad cancelled `ATRM` in 2019, nobody can trade it live. These ideas apply to cross-sectional universes that include delisted and OTC equities, and carry hindsight up to `data_through`:

- **Close delisted positions on `sec-edgar` termination dates.** Truncate `alpha-vantage-prices` positions at the Form 15 or Item 2.01 merger date instead of holding through stale post-merger bars (`2019-09-11` to `2019-10-07`). Source: section 3 and `registry/datasets/alpha-vantage-prices.yaml`. Refuted if EDGAR truncation changes neither realized return nor turnover across delisted tickers. `data_through: 2019-10-07`.
- **Filter wide-spread OTC microcaps out of reversal rules.** Test daily reversal ([Weekly Reversal](../literature/weekly-reversal-lehmann.md)) with and without a spread cap (`spread.bps <= 50`), following [A Taxonomy of Anomalies and Their Trading Costs](../literature/trading-costs-anomalies.md) and `#4985`. Refuted if gross reversal gains in wide-spread microcaps survive half-spreads, or if the spread cap lowers net Sharpe. `data_through: 2019-10-07`.
- **Screen out late filers and internal-control weaknesses.** Test avoiding microcaps with Item 4.01 material weaknesses or late 10-K filings across `sec-edgar` equities, following section 2 and `#2619`. Refuted if the screened universe fails to beat the unfiltered microcap benchmark on net Sharpe or tail loss. `data_through: 2019-10-07`.
