---
ticker: AF
written: 2027-01-01T02:43:18Z
quarter: 2027Q1
data_through: 2017-10-02
driver: ""
summary: >-
  Astoria Financial owned a large savings bank near New York City. Sterling Bancorp took it over
  on 2017-10-02, so nobody can trade this ticker now. The bank lost most of its market value in the
  crisis of 2008 and shrank for the eight years after it. A first takeover, by New York Community
  Bancorp, was called off in December 2016, and the second one followed eleven weeks later.
sources:
  - https://data.sec.gov/submissions/CIK0000910322.json
  - https://data.sec.gov/submissions/CIK0000910322-submissions-001.json
  - https://data.sec.gov/api/xbrl/companyfacts/CIK0000910322.json
  - https://data.sec.gov/submissions/CIK0001070154.json
  - https://data.sec.gov/api/xbrl/companyfacts/CIK0001070154.json
  - https://data.sec.gov/submissions/CIK0000910073.json
  - https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets
  - https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security
  - "Dataset alpha-vantage-prices, symbols STL and FLG (the daily closes of Sterling Bancorp and New York Community Bancorp; the registry has no ticker for either)"
  - "Dataset yahoo-finance, symbol KRE (a fund of US regional banks; the registry has no ticker for it)"
---

## 1. What it is

`AF` was the common stock of **Astoria Financial Corporation** (SEC CIK 910322). It was a Delaware company with its office in Lake Success, New York. The SEC classes it under federal savings institutions (SIC 6035). It traded on the NYSE in US dollars.

**It cannot be traded now.** Sterling Bancorp completed its takeover on 2017-10-02. The registry keeps `AF` so that a test on small banks can hold the ones that left the market.

- **The business.** It took deposits and lent them on property. In 2016, loans on homes earned $181.8 million of interest, and loans on commercial property earned $186.9 million. In 2009, homes earned $609.7 million.
- **It shrank.** Assets fell 28% from 2009 to 2016, and loans fell 34%.
- **It was not small by assets.** It is in `small-banks` because it traded under $10 million a day in 2013. Its assets were then about $16 billion.

| Item, at the end of the year | 2009 | 2010 | 2012 | 2014 | 2016 | June 2017 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Total assets, USD million | 20,252 | 18,089 | 16,497 | 15,640 | 14,559 | 14,148 |
| Loans, USD million | 15,781 | 14,223 | 13,224 | 11,957 | 10,417 | 9,900 |
| Deposits, USD million | 12,812 | 11,599 | 10,444 | 9,505 | 8,877 | 8,890 |
| Equity, USD million | 1,209 | 1,242 | 1,294 | 1,580 | 1,714 | 1,739 |
| Net interest income, USD million | 428.8 | 433.6 | 348.3 | 342.3 | 331.6 | 158.7 |
| Net income, USD million | 27.7 | 73.7 | 53.1 | 95.9 | 71.5 | 32.4 |
| Diluted earnings a share, USD | 0.30 | 0.78 | 0.55 | 0.88 | 0.62 | 0.28 |

The table comes from the company's XBRL facts. The last column gives the income of six months. Equity includes $129.8 million of preferred stock from March 2013.

**The takeover.** Holders received Sterling shares. This run read no filing text, so the ratio below is our estimate, not the contract's.

- **The ratio was about 0.875 of a Sterling share.** Sterling had 135,658,226 shares on 2017-07-26 and 224,707,726 on 2017-11-02. The rise is 0.8755 for each of the 101,717,865 `AF` shares. It can include a few shares issued for other reasons.
- **The price was about $2.2 billion.** Sterling's accounts give $2,189.7 million of stock issued for acquisitions in 2017, or $21.53 for each `AF` share.
- **It was above book value.** Common equity was $15.82 a share on 2017-06-30, and $14.00 without goodwill. So the price was about 1.36 times book value, and 1.54 times tangible book value.

**Trading it.**

- **Payouts.** It paid each quarter. The adjusted closes show about $0.26 a share in 2008, $0.13 from February 2009 and $0.04 from May 2012.
- **Liquidity.** The median value traded was about $13.9 million a day in the last 252 bars, or about 716,000 shares. In 2013 it was $5.6 million.
- **Costs.** `registry/tickers/AF.yaml` gives a quoted spread of 10.27 basis points from 2013, from the SEC's market data. Before 2013 the harness estimates a spread from daily highs, lows and closes ([Abdi and Ranaldo](../literature/abdi-ranaldo-chl-spread.md)).
- **Tax.** `open_familyoffice/costs/tax.py` treats the shares as an ordinary US stock. The US rules tax a gain held for 365 days or less as income. The UK rules tax net gains above GBP 3,000 a year at the gains rate. The Australian rules halve a gain held for at least 12 months. The New Zealand rules tax every gain as income. This report did not check how each country taxes the swap into Sterling shares.

## 2. Who runs it

Nobody runs `AF` now. These people ran it at the end. Their titles and trades come from the SEC's Form 4 data sets, from 2006 to 2017. The dates of officer changes come from 8-K Item 5.02 in EDGAR's index. This run was unattended and read no proxy statement and no text of an 8-K. So it gives no biographies and no pay, and it did not check for lawsuits or enforcement.

- **Monte N. Redman, president and chief executive.** Redman was chief financial officer until 2007, then president and chief operating officer. The first Form 4 with the title of chief executive is of 2011-07-05, and an 8-K of 2011-06-16 reports an officer change. So the job went to an insider.
  - Redman bought 25,278 shares on 2009-02-09 at $8.09, 24 days before the low.
  - Redman sold 485,868 shares from 2006 to 2017, at an average of $21.23. More than half, 254,545, were sold from 2017-08-01 to 2017-08-15 at $20.01.
  - Redman still held 515,272 shares directly at the close of the deal, and more through other accounts.
- **Frank E. Fusco, chief financial officer.** An 8-K of 2007-08-15 reports an officer change, and Fusco's first Form 4 with this title is of 2007-08-22. Fusco bought 6,000 shares on 2009-02-06 at $7.69, and the filings show no sale on the market. Fusco held 362,455 shares directly at the end.
- **Ralph F. Palleschi, chairman.** Palleschi was a director by 2006, and is chairman in the filings from 2013-01-04. The filings show no trade on the market.
- **Gerard C. Keegan, vice chairman and chief operating officer.** Keegan sold 343,828 shares from 2006 to 2017, at an average of $22.27, and bought none.
- **George L. Engelke, Jr., the chief executive before Redman.** Engelke sold 366,300 shares from January 2006 to April 2008, at an average of $26.10. The filings call Engelke a former chairman from December 2012.

**Most trades were sales.** Directors and officers sold 631,204 shares in 2006, the year of the highest close. John R. Chrin, a director, was the largest buyer: 66,503 common shares from 2010 to 2012, at an average of $11.68. From 2015 to 2017 the filings show no purchase on the market.

**Sales in August 2017.** Three officers sold 405,302 shares at an average of $19.80, while the second deal was pending. The last close was $21.50.

**Hindsight.** This account knows how the price moved after each trade. Many sales can follow the exercise of options or a vesting date, and this run did not separate them. It describes these people, and shows no edge.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | 4,509 daily bars from 1999-11-01 | No terms of the takeover |
| `sec-edgar` | 53 times of filings from 2010 | No text, and no filing before 2010 |
| `sec-xbrl` | The accounts, mostly from 2009 | No revenue, and no quarter of net income |
| `sec-insiders` | Form 4 trades from 2006 | Not in the ticker's registry file |
| `gdelt` | Nothing | No mention of the ticker |

- **The last bar is stale.** The last session with trades was 2017-09-29. The bar of 2017-10-02 copies its close of $21.50, with no volume. At Sterling's close that day, a holder received about $21.74, which is 1.1% more. The series does not say so.
- **Early filings are missing.** `sec-edgar` reads only the newest 1,000 filings of a company, which start here in January 2010. So it has no earnings release from the crisis, when the largest results days came. #2762 covers this fault.
- **The 8-K often came after the news.** Of the 49 earnings 8-Ks since 2010, 27 name an event of an earlier day. Five of these came after 16:00. So the field `8-K 2.02 close` gives those five a session too late. It is never too early. [The study of release times](../analyses/release-lag.md) describes the same fault for three larger companies.
- **Trades in another security.** `sec-insiders` also counts trades in the company's Series C preferred stock. Two directors bought 6,158 of these shares in October and November 2013, at about $22. The common stock then traded near $13. The dataset counts them with the common stock.
- **Prices before March 2005 are on a later share basis.** They are adjusted for splits, so some closes are fractions of a cent. Form 4 prices from before then are not adjusted.
- **No gap.** The longest gap between bars is 7 days, in September 2001.

**Survivorship:** `AF` is here because the basket `small-banks` includes banks that were delisted. The basket still lacks the banks that left before 2014.

Better sources to consider:

| Dataset | Provider | Access | What it adds | Impact |
| --- | --- | --- | --- | --- |
| Text of 8-Ks and merger proxy statements | SEC EDGAR | free | The ratio, the votes, and why the first deal ended | high |
| Delisting returns | CRSP | paid | What each holder received at the end | high |
| Bank call reports | FFIEC | free | Loans, deposits and bad loans of each bank, each quarter | medium |

## 4. How it behaves

- **Return and risk.** The stock returned 6.38% a year with dividends, with a volatility of 35.44%. The Sharpe ratio over bills is 0.31 ± 0.24, so chance alone can explain it. It turned $1.00 into $3.03, and `SPY` turned it into $2.60.
- **Largest loss.** It lost 78.75% from 2006-09-20 to 2009-03-05. It had not recovered when it left the market, eight and a half years later.
- **Shape.** The skew is 0.13 and the kurtosis is 13.51, against 3 for a normal distribution. The tail exponents are 2.33 ± 0.16 for losses and 2.28 ± 0.15 for gains, so extreme days are common on both sides.
- **Days that follow each other.** The autocorrelation at one day is −0.086, against a standard error of 0.015. Absolute returns have 0.304 at one day and 0.206 at 21 days, so wild periods last.

**Against regional banks.** The phases were chosen after the fact, from the chart. `KRE` is a fund of US regional banks that began in June 2006.

| Phase | From | To | `AF` | KRE | `SPY` |
| --- | --- | --- | ---: | ---: | ---: |
| Long rise | 1999-11-01 | 2006-09-20 | +223.1% | none | +8.8% |
| Financial crisis | 2006-09-20 | 2009-03-05 | −78.8% | −66.7% | −45.5% |
| First recovery | 2009-03-05 | 2010-04-23 | +196.9% | +103.2% | +81.9% |
| Second fall | 2010-04-23 | 2011-10-03 | −54.1% | −35.9% | −7.0% |
| Slow recovery | 2011-10-03 | 2015-07-23 | +108.3% | +155.1% | +106.5% |
| Before the first deal | 2015-07-23 | 2015-10-28 | +27.0% | −0.3% | −0.1% |
| First deal | 2015-10-28 | 2016-12-19 | +2.4% | +28.1% | +10.9% |
| Between the deals | 2016-12-19 | 2017-03-06 | +2.4% | +5.0% | +5.4% |
| Second deal | 2017-03-06 | 2017-09-29 | +16.8% | −0.8% | +7.2% |

So it fell further than its peers in both falls. The first deal tied it to one buyer while other banks rose.

**Results days were some of its largest.** Four of the 28 largest moves came on the day of an earnings 8-K, all in the crisis:

| Session | Return | Less SPY |
| --- | ---: | ---: |
| 2008-07-17 | +14.68% | +13.68% |
| 2009-01-29 | −16.11% | −12.86% |
| 2009-04-23 | −19.60% | −20.58% |
| 2009-07-23 | +15.01% | +12.80% |

- **The largest fall was 2009-04-23.** It opened at $7.63 after a close of $8.93. The 8-K came at 13:28 for an event of the day before, so the market had the news first.
- **Other large days were the market's.** It fell 17.3% on 2008-12-01 and 13.7% on 2008-10-15, when `SPY` fell 8.9% and 9.8%.
- **Calendar.** No weekday or month has a mean above two standard errors. Tuesday is the nearest, at 0.138% ± 0.071%.
- **Market conditions.** The mean is 0.137% ± 0.035% in condition 1, which holds on 55.1% of days. It is −0.144% ± 0.117% in condition 4, where the daily deviation is nearly twice as large. The other two are within one standard error of zero.
- **Other assets.** The correlation with `SPY` is 0.583, and the beta is 1.06 ± 0.05. The beta to `AGG` is −1.05 ± 0.24, so it tended to fall when bonds rose. The correlation is −0.048 with `GLD` and −0.013 with `BTC-USD`.
- **Dependency graph.** The latest build has no usable edge for `AF`.

## 5. What drives it

- **Losses on loans.** The company set aside $69.0 million for bad loans in 2008, $200.0 million in 2009 and $115.0 million in 2010. The 2009 charge was almost half of net interest income. From 2014 to 2016 it released $30.7 million of these reserves, which raised its profit.
- **Income fell, and costs did not.** Net interest income fell 24% from 2010 to 2016. Costs other than interest were $284.9 million in 2010 and $279.5 million in 2016. So the bank earned about 4% on its equity in 2016. That is a reason to sell a bank to one that can cut its costs, but this run read no statement of the board's reasons.
- **Cheaper deposits.** Time deposits fell from 63% of deposits in 2009 to 18% in 2016. Interest on deposits fell from $315.4 million to $26.9 million. [The Deposits Channel](../literature/deposits-channel-monetary-policy.md) finds that deposits leave when the policy rate rises. Here they left while rates were near zero.
- **Interest rates.** [Interest Rate Risk and Bank Equity Valuations](../literature/interest-rate-risk-bank-equity.md) finds that bank stocks fall after surprise rises in rates. [Banking on Deposits](../literature/banking-on-deposits-maturity-transformation.md) finds that US banks match the rate sensitivity of their income and their costs. This bank's net interest income fell as it shrank, so it does not test either claim.
- **Dividends.** The payout halved in February 2009 and fell by two thirds in May 2012. [Michaely, Thaler and Womack](../literature/dividend-initiations-omissions.md) study companies that stop a dividend, and find a drift down for a year. Here the stock rose in the year after each cut, but one stock is not a test, and a cut is not a stop.
- **Large holders.** Someone filed a Schedule 13D on 2015-08-03, twelve weeks before the first deal. Another came on 2016-12-20, the day that deal ended. EDGAR's index does not name the filer. [Brav and others](../literature/hedge-fund-activism-governance.md) find gains around such filings, the largest where the aim is a sale of the company.
- **Then the buyer's share price.** The daily correlation with New York Community went from 0.71 in the year before the first deal to 0.95 in the year after. The correlation with Sterling went from 0.68 in the year before the second deal to 0.97 during it.

**The gap to Sterling's offer.** This uses our estimated ratio of 0.875, so an error of 0.1 points or so is possible:

| Close | `AF` | Offer value | Gap |
| --- | ---: | ---: | ---: |
| 2017-03-06, the last before the news | $18.48 | $21.92 | +18.6% |
| 2017-03-07, the first after it | $20.65 | $20.87 | +1.1% |
| 2017-03-31 | $20.51 | $20.74 | +1.1% |
| 2017-05-31 | $18.52 | $18.77 | +1.3% |
| 2017-06-30 | $20.15 | $20.34 | +1.0% |
| 2017-07-31 | $20.18 | $20.21 | +0.2% |
| 2017-09-29, the last session | $21.50 | $21.57 | +0.3% |

The first row knows the terms, and the market did not. Most of the gain came at the open of the first session, where a rule that waits for the news can't get it. [Mitchell and Pulvino](../literature/merger-arbitrage-risk.md) say that the gap left is pay for the risk that a deal fails.

**The deal that failed did little harm.** `AF` rose 0.50% on the day it ended, and 4.18% on the next day. A failed deal usually costs the holder of the target. Here bank stocks had risen since the agreement, and a second buyer came. That is one case.

## 6. What the project knows

- **One strategy lists it.** `pead-small-banks-sue` holds small banks for about 60 sessions after a rise in earnings, and its verdict is rejected. It had no excess over the basket before costs, and trailed it after them. We didn't replay its trades in `AF`.
- **No portfolio holds that strategy.**
- **No strategy in the registry trades announced mergers.** The review of Mitchell and Pulvino is there, but no rule uses it.
- **Insider buying on larger stocks was rejected.** `insider-net-buyers` tests it on the S&P 100, which never held `AF` in our data.
- **Earlier draws.** No earlier draw in `registry/draws/` names `AF`, and this is its first report. The nearest reports are on [ESSA](ESSA.md), another bank that was taken over for shares, and on [SPFI](SPFI.md) and [MVBF](MVBF.md).

## 7. This quarter

### The quarter's news

`AF` stopped trading in 2017. So no event of 2027Q1 can move the series. These are the events of its two takeovers. The times are EDGAR's acceptance times in New York, and the returns are from `scripts/ticker_news.py`. We have the item numbers of the 8-Ks and not their text.

| Session | Event | Return | Less SPY |
| --- | --- | ---: | ---: |
| 2015-08-04 | Schedule 13D, 2015-08-03 17:29, after the close | +4.95% | +5.15% |
| 2015-10-29 | First deal, with New York Community: 8-K Item 8.01, 07:46, before the open | −7.65% | −7.60% |
| 2016-12-20 | The deal ends: 8-K Item 1.02, 09:06, before the open | +0.50% | +0.11% |
| 2016-12-21 | Schedule 13D, 2016-12-20 19:59, after the close | +4.18% | +4.46% |
| 2017-01-26 | 8-K Item 2.02, fourth-quarter results, 12:10, during the session | −0.16% | −0.05% |
| 2017-03-07 | Second deal, with Sterling: 8-K Item 8.01, 08:37, before the open | +11.74% | +12.04% |
| 2017-04-27 | 8-K Item 2.02, first-quarter results, 09:51, during the session | −0.29% | −0.37% |
| 2017-06-14 | 8-K Item 5.07, a vote of shareholders on 2017-06-13, 10:26, during the session | +0.24% | +0.37% |
| 2017-07-27 | 8-K Item 2.02, second-quarter results, 09:31, at the open | +1.02% | +1.11% |
| 2017-09-29 | The last session | −0.60% | −0.95% |
| none | 8-K Items 2.01, 3.01 and 5.01, 2017-10-02 08:55, and Form 25-NSE, 13:41 | none | none |

- **The first deal lowered the price.** New York Community fell 12.0% on 2015-10-29, and `AF` fell 7.65%. The stock had gained 27.0% since 2015-07-23, while regional banks stood still. So the price may have held hopes of a better offer.
- **The second deal raised it.** Sterling fell 4.8% on 2017-03-07, and `AF` rose 11.74% on 17.6 million shares. It rose 3.20% more on the next day, when Sterling recovered.
- **Sentiment.** Not applicable: `gdelt` has no mention of this ticker.

### Ahead

No market event can change the series from here to 2027-06-30. The company filed Form 15, which ends its duty to report, on 2017-10-12.

- **The old bars can still change,** if Alpha Vantage changes them or drops the stale one.
- **The buyer has gone too.** Our prices for Sterling end on 2022-01-31.
- **The next report** should read the two merger proxy statements (2016-03-16 and 2017-05-01) and the 8-K of 2016-12-20, if it runs with web access. They give the real ratio, and why the first deal ended.

## 8. Ideas

**Hindsight.** Each idea comes from the full history to 2017-10-02, and none is evidence of an edge. One stock can't test any of them, so each needs the basket `small-banks`.

- **Hold a bank after its takeover is called off.** Buy the target at the close of the first session after an 8-K with Item 1.02 that ends a merger. Hold it for 126 sessions, because a second buyer can come. Sell the same value of an equal-weighted basket of banks short. Source: section 5, where a second deal followed eleven weeks after the first ended. It needs Item 1.02 in `sec-edgar`, and the filing's text to show that the contract was a merger. Refuted if the mean return over the basket, net of costs, is not above zero by two standard errors. `data_through: 2017-10-02`.
- **Collect the gap of share deals between banks.** Buy the target at the close of the first session after the agreement, and sell the buyer's shares short in the deal's ratio. Close when the deal closes or ends. Source: [Mitchell and Pulvino](../literature/merger-arbitrage-risk.md), and the gap of section 5. [ESSA](ESSA.md) gives the same idea, so this is the same trial and not a new one. Refuted if the return after the spread and the borrow fee is not above bills by two standard errors, counting the deals that failed. `data_through: 2017-10-02`.
- **Follow a Schedule 13D on a bank.** Buy at the close of the first session after the first 13D on a bank, and hold for 60 sessions. Source: [Brav and others](../literature/hedge-fund-activism-governance.md), and the filing of 2015-08-03. The first jump comes before a follower can trade, so the test must start after it. It needs Form SC 13D in `sec-edgar`. Refuted if the return over the basket, net of costs, is not above zero by two standard errors. `data_through: 2017-10-02`.
- **Avoid banks that shrink with flat costs.** Each quarter, drop the third of the banks with the largest fall in assets over two years, if their costs did not fall. Hold the rest in equal shares. Source: section 5. It needs costs other than interest as a field of `sec-xbrl`. Refuted if the net Sharpe ratio is not above that of the whole basket. `data_through: 2017-10-02`.
