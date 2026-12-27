---
ticker: IYW
written: 2026-12-27T00:30:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  IYW is BlackRock's iShares U.S. Technology ETF, launched in May 2000 and tracking the
  ICB-based Russell 1000 Technology RIC 22.5/45 Capped Index since September 2021. Across
  26.6 years of daily bars it returned 8.88% a year at 27.27% volatility, including an
  81.90% dot-com drawdown that took 5,208 calendar days to recover. It carries a 0.37%
  expense ratio and lacks UK HMRC offshore reporting-fund status, creating a material fee
  and tax handicap against GICS peer VGT.
sources:
  - https://www.ishares.com/us/products/239522/ishares-us-technology-etf
  - https://www.blackrock.com/us/individual/literature/prospectus/p-ishares-us-technology-etf-3-31.pdf
  - https://www.lseg.com/en/ftse-russell/indices/russell-us
  - https://www.gov.uk/government/publications/offshore-funds-list-of-reporting-funds
---

## 1. What it is

`IYW` is the iShares U.S. Technology ETF (ISIN `US4642877215`), a US-domiciled open-end fund listed on NYSE Arca. It launched on May 15, 2000 as the iShares Dow Jones U.S. Technology Sector Index Fund. Effective September 20, 2021, BlackRock switched its benchmark from the Dow Jones U.S. Technology Index to the Russell 1000 Technology RIC 22.5/45 Capped Index.

The index draws US large-cap technology stocks from the Russell 1000 under the Industry Classification Benchmark (ICB). Because ICB classifies interactive media platforms inside Technology, `IYW` holds Meta Platforms and Alphabet alongside Apple, Microsoft, Nvidia, and Broadcom. By contrast, GICS-based `VGT` excludes Meta and Alphabet.

To satisfy Subchapter M Regulated Investment Company (RIC) diversification rules, FTSE Russell caps any single issuer at 22.5% of index weight. It also caps the combined weight of all issuers above 4.5% at 45% at each quarterly review (March, June, September, and December). The fund charges a 0.37% annual expense ratio and manages roughly \$23 billion to \$26 billion in assets. Over the 252 trading days through `2026-12-24`, median daily volume was 0.82 million shares (\$183.78 million). Four quarterly distributions in 2026 totaled \$0.289 a share (about 0.13% trailing yield).

Under `open_familyoffice/tax.py` and `open_familyoffice/offshore_funds/__init__.py`, US accounts pay standard dividend and capital-gains rates. UK taxable accounts face a steep penalty: `IYW` is absent from HMRC's approved offshore reporting-funds list, so `open_familyoffice/offshore_funds/__init__.py` records it as a non-reporting fund (`Fund()`). HMRC taxes every positive disposal gain in a UK general investment account as offshore income at marginal income rates rather than capital-gains rates.

## 2. Who runs it

BlackRock Fund Advisors (BFA), a subsidiary of BlackRock, Inc., manages `IYW` as its investment adviser. FTSE Russell (a subsidiary of London Stock Exchange Group) maintains and rebalances the Russell 1000 Technology RIC 22.5/45 Capped Index. Because `IYW` is an index-tracking fund rather than an operating company, individual corporate officers and Form 4 insider filings do not apply.

## 3. The data

`registry/tickers/IYW.yaml` registers one source: `yahoo-finance` daily bars (`IYW`). Our store holds 6,690 daily bars from `2000-05-19` through `2026-12-24`, with zero gaps longer than seven calendar days. The longest gap is seven days (`2001-09-10` to `2001-09-17`) during the post-9/11 market closure.

**Benchmark splice:** Total-return prices span two different benchmarks. Bars before September 20, 2021 reflect the Dow Jones U.S. Technology Index, while bars from that date forward reflect the Russell 1000 Technology RIC 22.5/45 Capped Index.

**What our copy cannot show:** We have no daily constituent weights, point-in-time ICB sector reclassifications, or quarterly capping-drift files. We also lack ETF creation or redemption flow series and intraday bid-ask spread history. Backtests that need constituent-level attribution or exact RIC rebalance turnover would require FTSE Russell constituent snapshots and daily BlackRock holdings files.

## 4. How it behaves

Across 6,689 daily returns (`2000-05-19` to `2026-12-24`), `IYW` compounded at 8.88% a year with 27.27% annualized volatility, yielding a Sharpe ratio over `DTB3` of 0.38 ± 0.19. Its worst drawdown was 81.90%, from `2000-07-17` to `2002-10-09`, and required 5,208 calendar days to recover.

Daily returns show positive skew (0.33) and heavy tails (kurtosis 10.41 against a normal value of 3). Hill tail exponents are 2.97 ± 0.16 on the lower tail and 2.57 ± 0.14 on the upper tail. Lag-1 raw autocorrelation is weakly negative (-0.043, Bartlett SE 0.012). Absolute-return autocorrelation is strongly persistent (0.258 at lag 1, 0.310 at lag 5, and 0.219 at lag 21).

Calendar patterns are modest relative to standard errors. Wednesdays averaged +0.108% (SE 0.048%) and Fridays averaged -0.052% (SE 0.045%). By month, May (+0.141%, SE 0.067%) and October (+0.129%, SE 0.080%) led, while September (-0.103%, SE 0.067%) and February (-0.066%, SE 0.071%) trailed.

Across the four `VIXCLS` and `T10Y2Y` market conditions, returns split sharply by volatility:

- Condition 1 (41.5% of days, n = 2,775): mean +0.090% ± 0.025%, period std 1.299%.
- Condition 2 (42.0% of days, n = 2,811): mean +0.072% ± 0.029%, period std 1.532%.
- Condition 3 (4.2% of days, n = 284): mean -0.277% ± 0.194%, period std 3.262%.
- Condition 4 (12.2% of days, n = 819): mean -0.062% ± 0.090%, period std 2.579%.

`IYW` moves tightly with US equities (`SPY` correlation +0.849, Newey-West beta 1.21 ± 0.03) and semiconductors (`SOXX` +0.892). It shows moderate correlation with `SCHD` (+0.662) and `BTC-USD` (+0.261, beta 0.11 ± 0.01), and sits nearly orthogonal to `AGG` (-0.008, beta -0.04 ± 0.13) and `GLD` (+0.077, beta 0.10 ± 0.03). The latest dependency graph records no usable edge.

Its largest single-day gains clustered around policy shocks and bear-market squeezes: +17.79% on `2001-01-03` (inter-meeting Federal Reserve rate cut) and +13.58% on `2025-04-09` (90-day reciprocal tariff pause). Other top rallies hit +11.41% on `2002-05-08`, +11.39% on `2000-12-05`, and +11.30% on `2020-03-13`. Its steepest single-day drops occurred during systemic liquidity panics: -13.62% on `2020-03-16`, -9.92% on `2020-03-12`, -8.38% on `2008-09-29`, -8.13% on `2001-01-02`, and -7.96% on `2001-03-28`.

## 5. What drives it

Three structural forces govern `IYW`. First, industry taxonomy sets its constituent boundary. [Bhojraj, Lee, and Oler (2003)](../literature/industry-classification-schemes.md) show that classification schemes materially alter return comovement and valuation peer groups among large-cap US stocks. Because `IYW` uses ICB while `VGT` uses GICS, platform conglomerates such as Meta and Alphabet drive ongoing tracking differences between the two funds.

Second, profitability uncertainty and long cash-flow duration amplify valuation swings. [Pástor and Veronesi (2006)](../literature/nasdaq-bubble-late-1990s.md) show that uncertainty about future profitability raises technology valuations and return volatility convexly when discount rates are low. [Dechow, Sloan, and Soliman (2004)](../literature/implied-equity-duration.md) show that long-duration growth stocks suffer disproportionately when long-term Treasury yields climb. [Pástor and Veronesi (2009)](../literature/technological-revolutions-stock-prices.md) link technological adoption cycles to boom-bust beta shifts.

Third, intangible capital dominates technology balance sheets. [Peters and Taylor (2017)](../literature/intangible-capital-investment-q.md) show that R&D and organization capital explain corporate investment far better than physical plant and equipment in high-tech industries. Related reviews in `docs/literature/` cover [R&D valuation](../literature/rd-stock-valuation.md), [industry momentum](../literature/industry-momentum.md), [volatility-managed portfolios](../literature/volatility-managed-portfolios.md), and [value and momentum everywhere](../literature/value-momentum-everywhere.md).

## 6. What the project knows

`IYW` is newly registered in this repository, so no prior strategy, portfolio, or earlier draw targeted it before this research cycle. Its closest registered peers are GICS-based `VGT`, Nasdaq-100 tracker `QQQ`, and semiconductor ETFs `SMH` and `SOXX`.

## 7. This quarter

### The quarter's news

From `2026-09-30` to `2026-12-24`, `IYW` fell 14.51% while gaining 13.51% year to date. It closed at \$226.35 on `2026-12-24`, down 16.92% from its total-return high of \$272.46 set on `2026-10-06`. Its largest Q4 swings occurred on `2026-11-23` (+8.61%), `2026-11-05` (-6.93%), `2026-11-20` (-6.50%), and `2026-12-17` (+5.22%).

Scheduled macro and index events in Q4 2026 produced modest session moves relative to `SPY` (from `scripts/ticker_news.py`):

| Session | Event | Return | Less SPY |
| --- | --- | ---: | ---: |
| 2026-10-28 | FOMC policy decision (during session) | +0.52% | +0.17% |
| 2026-12-09 | FOMC policy decision (during session) | +0.19% | +0.14% |
| 2026-12-18 | Russell quarterly RIC capping rebalance (close) | +1.88% | +0.41% |

`IYW` went ex-dividend on `2026-12-15` for \$0.098 a share. For `gdelt` sentiment: Not applicable, because `gdelt` has no series for `IYW`.

### Ahead

FTSE Russell conducts the next quarterly RIC 22.5/45 capping review in March 2027, followed by the annual Russell 1000 reconstitution in June 2027. `IYW`'s next quarterly dividend ex-date falls in mid-March 2027. Because mega-cap weights frequently drift near the 22.5% single-issuer and 45% aggregate caps, quarterly rebalances remain a recurring source of mechanical weight shifts.

## 8. Ideas

- **ICB versus GICS taxonomy spread (`IYW` / `VGT`).** Source: [Bhojraj, Lee, and Oler (2003)](../literature/industry-classification-schemes.md). Test: monthly relative-strength rotation between `IYW` and `VGT` fails if it underperforms a 1/N buy-and-hold benchmark on net Sharpe or fails StepM out of sample. `data_through: 2026-12-24`.
- **Long-duration tech versus short-duration income or physical capital (`IYW` / `SPYD` and `IYW` / `XOM` on `DGS10`).** Source: [Dechow, Sloan, and Soliman (2004)](../literature/implied-equity-duration.md) and [Peters and Taylor (2017)](../literature/intangible-capital-investment-q.md). Test: weekly `DGS10` regime switch holding `IYW` below the 252-day yield median and `SPYD` or `XOM` above median fails if it trails 1/N on net Sharpe or drawdown. `data_through: 2026-12-24`.
- **Volatility-managed uncertainty trend (`IYW` on `VIXCLS`).** Source: [Pástor and Veronesi (2006)](../literature/nasdaq-bubble-late-1990s.md) and [Moreira and Muir (2017)](../literature/volatility-managed-portfolios.md). Test: weekly 15% volatility-targeted trend filter holding `IYW` when 126-day return is positive and `VIXCLS < 25` fails if it trails `IYW` buy-and-hold on net Sharpe or fails StepM. `data_through: 2026-12-24`.
- **Uncorrelated macro barbells (`IYW` / `GLD` and `IYW` / `TLT`).** Source: [Asness, Moskowitz, and Pedersen (2013)](../literature/value-momentum-everywhere.md). Test: monthly dual-momentum 15% volatility-targeted rotation between `IYW` and `GLD` or `TLT` fails if it does not beat 1/N on net Sharpe and drawdown out of sample. `data_through: 2026-12-24`.
- **Broad-market and sub-sector momentum (`IYW` / `SPY`, `IYW` / `QQQ`, `IYW` / `SMH`, `IYW` / `SCHD`).** Source: [Moskowitz and Grinblatt (1999)](../literature/industry-momentum.md). Test: monthly dual-momentum rotation against `SPY`, `QQQ`, `SMH`, or `SCHD` fails if net Sharpe trails 1/N after transaction costs and taxes. `data_through: 2026-12-24`.
