---
ticker: EIDO
written: 2026-12-08T18:20:00Z
quarter: 2026Q4
data_through: 2026-12-07
driver: ""
summary: >-
  A US fund of Indonesian shares, and four Indonesian banks make up about half of it. Our
  copy has daily bars from 2010-05-07 with no long gap, but the 2010 closes can be stale.
  2026 was its worst year, as MSCI froze Indonesia and then proposed to move it out of its
  emerging-market indexes.
sources:
  - https://www.ishares.com/us/products/239661/ishares-msci-indonesia-etf-eido
  - https://www.ishares.com/us/products/239661/ishares-msci-indonesia-etf/latest-holdings.csv
  - https://www.ishares.com/us/literature/prospectus/p-ishares-trust-emerging-8-31.pdf
  - https://app2.msci.com/webapp/index_ann/DocGet?pub_key=4YgVKowBJiE%3D&lang=en&format=html
  - https://www.financialcontent.com/article/bizwire-2026-10-15-msci-launches-a-consultation-on-a-proposal-to-reclassify-indonesia-from-emerging-market-to-standalone-market-status
  - https://www.msci.com/eqb/pressreleases/archive/ir_dates.pdf
  - https://www.heygotrade.com/en/news/msci-indonesia-index-review-takes-effect/
  - https://www.bi.go.id/en/publikasi/ruang-media/news-release/Pages/sp_2825426.aspx
  - https://www.bi.go.id/id/publikasi/kalender/default.aspx
  - https://en.tempo.co/read/2123636/ftse-russell-removes-14-indonesian-stocks-from-global-indexes
  - https://www.thejakartapost.com/news/2020/09/10/news-on-jakartas-retightening-psbb-triggers-idx-circuit-breaker.html
  - https://thejakartapost.com/business/2026/06/16/peace-hope-brings-market-rebounds-but-ri-not-out-of-the-woods-yet
  - https://www.thenationalnews.com/sport/football/2026/11/03/afc-postpones-2027-asian-cup-in-saudi-arabia-due-to-security-concerns/
  - https://www.irs.gov/pub/irs-lbi/tax-treaty-table-1.pdf
  - "Burnham, T. C., Gakidis, H., & Wurgler, J. (2018). Investing in the Presence of Massive Flows: The Case of MSCI Country Reclassifications. Financial Analysts Journal, 74(1), 77-87."
  - "Levy, A., & Lieberman, O. (2013). Overreaction of country ETFs to US market returns. Journal of Banking & Finance, 37(5), 1412-1421."
---

## 1. What it is

`EIDO` is the iShares MSCI Indonesia ETF, a US fund of Indonesian shares run by BlackRock Fund Advisors. It started on 2010-05-05. It tracks the MSCI Indonesia IMI 25/50 Index, net of dividend tax, in US dollars. Before 2019-05-28 it tracked the MSCI Indonesia Investable Market Index, which had no 25/50 cap.

**Index.** The index covers large, mid and small Indonesian companies, weighted by free-float market value. MSCI caps each group of companies under common control at 25%. The groups above 5% may sum to at most 50%. The fund holds a representative sample of the index, not every share. Its turnover was 16% in the fiscal year that the prospectus reports.

**Holdings on 2026-12-07.** The fund held 47 positions and $487 million. Four banks made up 49% of it: Bank Central Asia (22.35%), Bank Rakyat Indonesia (12.98%), Bank Mandiri (9.69%) and Bank Negara Indonesia (4.40%). Telkom Indonesia (4.22%) and Astra International (4.14%) came next. By sector, financials were 51.5%, energy 13.5%, consumer staples 9.6% and materials 8.7%. So the fund is mostly a holding in Indonesian banks, priced in rupiah and quoted in dollars.

**Venue, hours and costs.** It trades on NYSE Arca in US dollars, from 09:30 to 16:00 Eastern Time. The Jakarta exchange does not trade during that session. The expense ratio is 0.59% a year. iShares gives a 30-day median bid-ask spread of 0.09%. The median day of the last 252 bars traded 0.91 million shares, or $12.2 million. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), an order pays $0.005 a share, with a $1.00 minimum and a 1% cap. At $10.66 a share, $0.005 is about 5 basis points. The model's default borrow fee is 0.20% a year. We have no borrow rate for this fund, and the real one may be higher.

**Tax (`open_familyoffice/costs/tax.py`).** The fund is a US company for tax, so its gains follow each regime's rules for shares:

- **US (2026):** first in, first out, with the wash-sale rule. Gains held for more than 365 days pay the long-term rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption. For a fund without UK reporting status, a gain on sale pays income tax. This report did not check EIDO's status, and `tax.py` does not model it.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income. Larger foreign holdings can fall under the Foreign Investment Fund rules.
- **UAE (2026):** no personal tax on gains.
- **Dividends:** the model withholds US tax at 0% (US), 15% (UK, Australia, New Zealand) or 30% (UAE). Indonesia's own tax on dividends is paid inside the fund, so the fund's distributions are already net of it.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The one registered source is `yahoo-finance`, symbol `EIDO`: 4,172 daily bars from 2010-05-07 to 2026-12-07.

- **Gaps:** none is longer than 7 days. The longest is 5 days, when Hurricane Sandy closed the US exchanges in October 2012.
- **Thin early bars:** the first bar traded 1,600 shares. One of the best days, 2010-05-26 (+9.71%), traded 300 shares. Three bars have no volume, and eight have an equal high and low. Such closes can be stale, so treat the 2010 returns with care.
- **Splits and dividends:** the store has no split. It has semi-annual dividends, in June and December, and some years have a second small payment on 30 December. `open_familyoffice/data/markets/actions.py` builds total returns from the close and the dividends.
- **Timing:** the close is at 16:00 New York time, hours after Jakarta closed. A fund return on one date mixes that day's Jakarta session with US news that Jakarta has not yet priced.
- **Survivorship:** the dataset drops delisted assets. EIDO is alive, so its own history is whole. A study of all country funds would miss the closed ones.

**What our copy cannot show, and better sources:**

- **Net asset value and premium** (iShares, free, high): the fund page publishes both. They would split a fund return into a Jakarta part and a US-session part.
- **The rupiah rate** (Bank Indonesia's JISDOR, free, medium): it would split the dollar return into shares and currency.
- **MSCI announcements** (MSCI, free, high): a dated list of country reclassifications with announcement and effective dates. No registered dataset has one.
- **Quotes and borrow rates** (paid, medium): daily bars only estimate the spread, and the borrow fee is a default.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py EIDO` through 2026-12-07. They describe the past and test nothing.

- **Return and risk:** the fund lost 2.33% a year over 16.6 years, at a volatility of 27.13%. Its Sharpe ratio over bills was −0.01 ± 0.25, so the data cannot tell it from zero.
- **Largest loss:** 64.28%, from 2013-05-20 to 2026-10-19. It has not recovered. The high is more than 13 years old.
- **Shape:** the skew is −0.34 and the kurtosis 11.71, against 3 for a normal distribution. The tail exponents are 2.48 ± 0.17 for losses and 2.73 ± 0.19 for gains. Both are below 3, so the tails are heavy and a volatility figure understates the risk.
- **Autocorrelation:** returns show none at lags 1, 5 and 21 (−0.008, 0.014 and 0.005, standard error 0.015). Absolute returns do (0.280, 0.210 and 0.097), so volatility clusters.
- **Calendar:** Wednesday has the highest mean (+0.116% ± 0.059%) and Monday the lowest (−0.103% ± 0.063%). July (+0.117% ± 0.065%) has the highest monthly mean. None is more than two standard errors from zero, out of 17 means looked at.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The mean was +0.057% ± 0.034% in condition 1 and −0.203% ± 0.247% in condition 4. The daily standard deviation rose from 1.554% to 3.651%.
- **Benchmarks:** the correlation with SPY is 0.578, with a beta of 0.92 ± 0.04. With AGG it is 0.045, with GLD 0.137 and with BTC-USD 0.144.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The events below happened at the same time as the moves. The report did not test that they caused them.

| Date | EIDO | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2026-10-16 | −14.90% | −1.11% | MSCI proposed Standalone Market status on the evening before. This is the worst day in the history. |
| 2020-03-16 | −14.17% | −10.94% | The Covid crash |
| 2020-03-12 | −13.07% | −9.57% | The Covid crash |
| 2011-09-22 | −11.96% | −3.23% | A global fall in shares |
| 2026-01-28 | −10.01% | −0.01% | MSCI froze index increases for Indonesian shares on the evening before |
| 2020-09-10 | −8.38% | −1.74% | Jakarta brought back its Covid limits, and the exchange halted trading |
| 2013-09-18 | +9.46% | +1.16% | The Federal Reserve did not slow its bond purchases |
| 2020-03-26 | +14.60% | +5.84% | The rebound from the Covid low |

Through 2026-12-07 the fund's total return for 2026 was −42.0%, its worst calendar year. Two of its six worst days are in 2026, and SPY barely moved on either. June 2026 was also rough: −6.34% on 2026-06-05, then +7.41% on 2026-06-09. The Jakarta index set a multi-year low on 2026-06-08.

## 5. What drives it

1. **Index status and foreign flows.** Funds that track MSCI's emerging-market indexes must sell a country that leaves them. On 2026-01-27 MSCI stopped increases in foreign inclusion factors and share counts, additions, and moves to a larger size segment. It named doubts about the true free float. On 2026-10-15 it proposed to move Indonesia to Standalone Market status, outside the emerging-market indexes.
2. **The rupiah.** The shares trade in rupiah, and the fund trades in dollars. Bank Indonesia raised its rate by 25 basis points to 6.00% on 2026-11-18. It named the stability of the rupiah as a reason. Higher rates also change bank margins and credit losses, and banks are half the fund.
3. **Global risk.** The beta to SPY is close to 1, and the worst clusters of days came in global crises.
4. **Commodities.** Energy and materials are 22% of the fund. The gold correlation is low, and this report did not measure coal, nickel or palm oil.

**Literature.** Reviews that the project has:

- [Sports Sentiment and Stock Returns](../literature/sports-sentiment.md) (Edmans, García and Norli, 2007): national football losses and country indices. The project's test after 2004 did not find the effect.
- [Value and Momentum Everywhere](../literature/value-momentum-everywhere.md) (Asness, Moskowitz and Pedersen, 2013): momentum and value across country indices. Its country sample covers developed markets only.

Two papers have no review yet. This report read only their abstracts, or search extracts of them:

- **#2225:** Burnham, Gakidis and Wurgler (2018) study MSCI country reclassifications. They report that prices overshoot between the announcement and the effective date, and that the effect largely reverses within a year.
- **#2226:** Levy and Lieberman (2013) study country funds inside the day. They report that the S&P 500 dominates a fund's price outside its home market's hours, which suggests an overreaction. Jakarta does not trade during the US session.

## 6. What the project knows

Two strategies use `EIDO`, as one of 39 country funds. Both are in the family `soccer-loss-both-short`, tested through 2026-12-04. No portfolio uses it.

| Strategy | Rule | Net return a year | Net Sharpe | Largest loss | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `soccer-loss-short` | Short the fund of a team that lost a cup match, for one session | −3.2% | −0.95 | −67.6% | **rejected** |
| `soccer-loss-both-short` | Short both teams' funds over the session after a cup match | −6.1% | −1.50 | −86.9% | **rejected** |

Both compare with cash, which earned 2.4% a year. `soccer-loss-short` failed the deflated Sharpe ratio (0.000 against 0.95), StepM and the excess after costs and tax. Its costs took 430% of its Sharpe ratio before costs. The paper [Does the Soccer Loss Effect Survive Out of Sample?](../../papers/soccer-loss-effect/README.md) found +1.7 basis points on the losers' funds over 198 date portfolios from 2005. The source's effect was −21.2 basis points.

The lesson for `EIDO` is about cost. A one-session trade in a country fund pays two commissions and a spread, so a small effect does not survive.

**Earlier draws.** No earlier draw names `EIDO`. `draw-1208174908`, this one, is its first research draw.

## 7. This quarter

Known events from 2026-12-08 to the end of 2027Q1 (2027-03-31), and the later dates that the market is waiting for:

- **2026-12-16, Bank Indonesia:** its calendar shows the last meeting of the year on 15 and 16 December. This date comes from a search extract of the calendar. The 2027 dates were not found.
- **Mid-December, dividend:** the last three mid-December ex-dates were 2023-12-20, 2024-12-17 and 2025-12-16. The 2026 date was not found.
- **2027-02-09, MSCI's February review:** it takes effect on 2027-03-01. The freeze stays until further notice. So shares can leave the index or move to a smaller segment, but none can join. The November review took the MSCI Indonesia Index from nine companies to seven from 2026-12-01. The fund's broader index also lost companies.
- **March 2027, FTSE Russell:** its limits on Indonesian shares last until at least that review, as Tempo reports. This report read only a search extract of the article.
- **2027-04-30, MSCI's consultation closes:** MSCI may publish an interim update before then.
- **By 2027-06-30, MSCI's decision:** MSCI expects to go ahead unless it finds clear evidence of material improvements. The release gives no effective date.
- **Football:** the Asian Cup was due in January 2027, with Indonesia in it. The Asian Football Confederation moved it to 23 December 2027. So the two strategies above have no Asian Cup match in this window.

**Fund risk.** A Standalone Market can still have an MSCI country index, so the change does not by itself close the fund. This report found no notice from BlackRock about the fund's future. Fewer companies and the 25/50 caps could force the fund to trade more.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`.

- **Buy a downgraded country's fund after the effective date.** Hold the US-listed fund for one year after MSCI moves its country to a less-tracked index. Use every reclassification since 2000 with a listed fund, not Indonesia alone. Source: Burnham, Gakidis and Wurgler (2018, #2225). It needs a dated list of MSCI events. Refuted if the mean excess return over EEM across events after the paper's sample is not positive after costs. `data_through: 2026-12-07`.
- **Fade the US session in funds of closed markets.** Use the registered Asian country funds, and compare each return with its usual beta to SPY. Short the funds that rose most beyond it, and buy those that fell most, for one day. Source: Levy and Lieberman (2013, #2226). Refuted if the net Sharpe ratio is not above zero after the spread and commissions, or if it fails the deflated Sharpe ratio. The soccer strategies show how hard that cost test is. `data_through: 2026-12-07`.
- **Monthly momentum across country funds.** Rank the registered country funds by their return from 12 months to 1 month before, and hold the top third. Monthly trades cost far less than daily ones. Source: Asness, Moskowitz and Pedersen (2013, `docs/literature/value-momentum-everywhere.md`). Refuted if it does not beat equal weights in the same funds after costs and tax, or if it fails StepM. `data_through: 2026-12-07`.
