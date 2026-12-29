---
ticker: PS
written: 2026-12-29T23:21:00Z
quarter: 2026Q4
data_through: 2026-12-28
driver: ""
summary: >-
  PS is the stock of Pershing Square Inc., which listed on the NYSE in April 2026. It more than
  doubled in its first eight sessions, and in the fourth quarter it lost about half of its value
  in ten weeks. Our copy covers only eight months, so it can show how wild the stock is, but not
  what it earns over time.
sources:
  - "Registry dataset alpha-vantage-prices, series PS (daily bars, 2026-04-29 to 2026-12-28), and PSUS, read for this report only"
  - "Registry dataset alpha-vantage-listing-fees, series PS (one bar, 2026-08-06)"
  - "Registry dataset alpha-vantage-earnings, series PS (three reports, 2026-06-05 to 2026-11-03), read for this report only"
  - "Registry dataset sec-edgar, series 2026053 (the end of a former name, and 8-K Item 2.02 events, 2026-04-23 to 2026-11-02), read for this report only"
  - "Registry dataset sec-xbrl, series 2026053.* (assets, liabilities, equity, cash, long_term_debt, revenue_q, eps_diluted_q, shares_outstanding), read for this report only"
  - "Registry datasets sec-insiders and sec-insider-owners, series 2026053 (Form 4 filings from 2026-04-01), read for this report only"
  - "The SEC's list of tickers and CIKs (company_tickers.json), our copy of 2026-12-03"
  - "Registry dataset yahoo-finance, series SPY, IWM, QQQ and BRK-B"
  - "Field, L. C., & Hanka, G. (2001). The expiration of IPO share lockups. Journal of Finance, 56(2), 471-500."
  - "Ritter, J. R. (1991). The long-run performance of initial public offerings. Journal of Finance, 46(1), 3-27."
---

## 1. What it is

`PS` is the common stock of Pershing Square Inc. (SEC CIK 2026053). It trades on the NYSE in US dollars. Our first bar is 2026-04-29, and `alpha-vantage-listing-fees` takes that day as the listing. The company changed its name just before that: `sec-edgar` dates the end of a former name to 2026-04-23. It doesn't give the old name.

An unattended run wrote this report. It read the project's registered datasets, `backtests/` and `docs/literature/`, and it fetched no web page. So it can't describe the business, the terms of the listing or the share classes. No dataset here states them.

**Size.** The figures are from `sec-xbrl`, as filed.

| Item | Value | Date or quarter |
| --- | ---: | --- |
| Shares outstanding | 400 million | 2026-10-30 |
| Market value, at the last close | about $15.3 billion | 2026-12-28 |
| Total assets | $1,882 million | 2026-09-30 |
| Total liabilities | $475 million | 2026-09-30 |
| Long-term debt | $294 million | 2026-09-30 |
| Equity | $1,407 million | 2026-09-30 |
| Revenue | $56.6 million | Third quarter of 2026 |
| Revenue, a year before | $66.2 million | Third quarter of 2025 |

So the market pays about 11 times the equity, and about 67 times four quarters of the latest revenue. The price rests on what buyers expect, and not on what the company reported so far.

**A second ticker has almost the same name.** The SEC's list also has `PSUS`, Pershing Square USA, Ltd. (CIK 2002660). Its first bar is on the same day. The two are different securities, and section 4 shows that they move very differently.

**Liquidity.** The median day traded 0.33 million shares, or about $13 million. In the fourth quarter it was 0.52 million shares, or about $22 million.

**Costs.**

- **Spread:** the registry has 45.69 basis points. It is fitted from the first 100 days, and not measured (`scripts/listing_spreads.py`).
- **Commission:** `ibkr-us-stocks` charges $0.005 a share with a minimum of $1 (`open_familyoffice/costs/costs.py`), which is about 1.3 basis points at the last close.
- **Fee to borrow:** about 35.6% a year on 2026-08-06, as the stock's options showed. That is very dear. Section 3 says why the figure is uncertain.

**Tax** (`open_familyoffice/costs/tax.py`). The model treats `PS` as any US share:

- **US:** first in, first out, with the wash-sale rule.
- **UK:** share matching, with the Section 104 pool.
- **Australia:** the 50% discount after 12 months.
- **New Zealand:** a gain from trading is income.
- **UAE:** no personal tax on gains.

Dividends pay the model's US withholding.

## 2. Who runs it

**The names are missing.** No dataset that this run could read names the chief executive, the chief financial officer or the chair. `sec-edgar` keeps earnings dates and a few other events, and it doesn't keep changes of officers (8-K Item 5.02). So this report gives no name and no history. The next renewal with web access should read the prospectus and the first proxy statement.

**What insiders traded.** The Form 4 filings from 2026-04-01 on show one purchase and no sale on the open market:

- **The purchase:** 800,000 shares for $19.0 million, or about $23.77 a share. Eight filings reached the SEC by 2026-05-04, and the purchase is in the ones of two owners.
- **The buyers:** owner 1056513 is an officer, a director and a holder of more than 10%. Owner 2129701 is a holder of more than 10%. Both report the same shares, so this is one trade and not two. The dataset gives each owner's CIK, and not a name.
- **Since then:** one filing, on 2026-08-19, with no purchase or sale on the open market.

The average price is close to the first day's prices. The stock closed on 2026-12-28 well above it. One purchase at a listing says little about what comes next.

## 3. The data

`registry/tickers/PS.yaml` names two sources.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | 168 daily bars, 2026-04-29 to 2026-12-28 | Eight months only |
| `alpha-vantage-listing-fees` | One fee to borrow, on 2026-08-06 | One day, read from wide quotes |

This report also read five datasets that the registry doesn't name for `PS`: `sec-edgar`, `sec-xbrl`, `sec-insiders`, `sec-insider-owners` and `alpha-vantage-earnings`. They hold data for this company, so the ticker could list the ones that a rule needs.

- **A short sample.** The numbers block has 167 returns. Its Sharpe ratio of 1.13 has a standard error of 1.23, so it can't be told from zero.
- **Gaps:** none. `PS` has a bar on each day that `SPY` has one. The longest gap is the weekend of Memorial Day, 2026-05-22 to 2026-05-26.
- **Dividends:** the adjusted close shows two, with ex-dates of 2026-07-13 and 2026-10-09. They are about 0.36% and 0.19% of the price.
- **The fee is an estimate.** It comes from put-call parity on one day. The options' quotes were wide, and the calls and puts can be exercised early. A broker's fee could be far lower or higher.
- **The symbol is reused.** `congress-trades` has five bars under `PS`, from 2019-03-11 to 2020-05-07. This company wasn't listed then, so those trades are in another company. No strategy that holds `PS` reads that dataset. A rule that did would need a window of dates.
- **Revenue has holes.** `sec-xbrl` has quarterly revenue for 2025 and 2026, but no value for the fourth quarter of 2025. It has no net income for any period, and only quarterly earnings per share.

**Survivorship:** `PS` is in the registry because it is in the basket `new-listings`. That basket takes companies by their listing and their options, and not by their returns. But a new stock with no readable fee is left out.

**What our copy cannot show, and better sources:**

| Dataset | Provider | Access | What it adds | Impact |
| --- | --- | --- | --- | --- |
| The prospectus and the first proxy statement | SEC EDGAR | free | The business, the officers, the share classes and the end of the lock-up | high |
| Daily fees to borrow | iBorrowDesk, from Interactive Brokers' list | paid | The true cost of a short, on each day | high |
| 8-K events of every item | SEC EDGAR | free | Dates for the large moves that section 7 can't explain | medium |

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py PS`, through 2026-12-28, and from the daily bars. They describe eight months and test nothing.

**Return and risk.** The return is 100.24% a year at 97.70% volatility. The first figure misleads. Over the eight months the stock rose 58.7%. It more than doubled in the first eight returns, and it lost 26.3% after that.

| Phase | From | To | `PS` | `PSUS` | `SPY` |
| --- | --- | --- | ---: | ---: | ---: |
| The rise after the listing | 2026-04-29 | 2026-05-11 | +115.2% | +0.6% | +3.9% |
| The first fall | 2026-05-11 | 2026-06-25 | −43.1% | −9.7% | −0.4% |
| The climb to the high | 2026-06-25 | 2026-10-06 | +102.4% | +1.7% | +6.4% |
| The second fall | 2026-10-06 | 2026-12-14 | −48.8% | −2.7% | −10.8% |
| The rebound | 2026-12-14 | 2026-12-28 | +25.1% | +1.6% | +6.2% |
| The whole record | 2026-04-29 | 2026-12-28 | +58.7% | −8.8% | +4.3% |

The phases were chosen after the fact, from the chart.

- **Largest loss:** 48.81%, from 2026-10-06 to 2026-12-14. The stock hasn't recovered.
- **Shape:** the skew is 1.53 and the kurtosis is 9.90, against 3 for a normal distribution. The tail exponents are 3.76 ± 1.19 for losses and 2.00 ± 0.63 for gains. So the largest days were gains.
- **Large days are common.** The stock moved by more than 5% on 51 of 167 days. In the fourth quarter it did so on 15 of 61.
- **Autocorrelation:** 0.123 at one day, with a standard error of 0.077. That is within two errors of zero. The size of moves persists: 0.238 at one day and 0.309 at five days. At 21 days it is gone (−0.014).
- **The calendar:** no weekday mean is two standard errors from zero. By month, August's is (1.252% ± 0.585%). With one year of data, each month is one sample, so this shows no season.
- **Market conditions:** 166 of the 167 returns came in condition 2, so the block can't compare conditions.

**What it moves with.** On daily returns, the beta to `SPY` is 1.94 ± 0.31, but the correlation is only 0.331. So most of the movement is the stock's own. The correlation is 0.037 with `AGG`, 0.295 with `GLD` and 0.221 with `BTC-USD`. On the 35 weekly returns:

| Fund or stock | Correlation | Beta |
| --- | ---: | ---: |
| `QQQ` | 0.476 | 1.42 |
| `SPY` | 0.464 | 2.05 |
| `PSUS` | 0.369 | 1.28 |
| `IWM` | 0.296 | 1.22 |
| `BRK-B` | 0.040 | 0.20 |

With 35 weeks, a correlation has a standard error of about 0.17. So the order of the top four means little.

**The largest moves:**

| Date | `PS` | `SPY` | What our data holds |
| --- | ---: | ---: | --- |
| 2026-05-01 | +35.7% | +0.3% | The third session |
| 2026-05-11 | +25.2% | +0.2% | The ninth session |
| 2026-05-08 | +15.8% | +0.8% | Nothing dated |
| 2026-04-30 | +15.7% | +1.0% | The second session |
| 2026-09-18 | +13.7% | +0.1% | Nothing dated. 2.3 million shares traded |
| 2026-11-10 | −14.9% | −0.4% | Nothing dated |
| 2026-10-13 | −12.1% | −0.0% | Nothing dated |
| 2026-09-09 | −12.1% | −0.5% | Nothing dated |
| 2026-09-01 | −10.3% | −0.7% | Nothing dated |
| 2026-05-04 | −10.0% | −0.4% | The Form 4 filings of section 2 |

None of these ten days is a results day.

**The dependency graph** has no usable edge for `PS` in its latest build. Eight months is too short for one.

## 5. What drives it

No dataset here says what the company does, so this section keeps to what the data can support.

- **Expectations.** At about 67 times its yearly revenue, the stock has little to hold it to one price. A small change in what buyers expect moves it a lot.
- **A dear share to borrow.** The options implied a fee to borrow of about 35.6% a year. [D'Avolio](../literature/market-for-borrowing-stock.md) finds a mean fee of 4.30% for stocks that are hard to borrow, and links such fees to low institutional ownership and to disagreement. When a short is that dear, sellers who think the price is too high can't easily act on it.
- **What the options said.** The fee is a gap from put-call parity. [Cremers and Weinbaum](../literature/put-call-parity-deviations.md) find that stocks with dear puts trail those with dear calls. `PS` did the opposite in the hundred days after our reading (section 6). One stock is no test.
- **The mood of private investors.** [Lee, Shleifer and Thaler](../literature/investor-sentiment-closed-end-fund-puzzle.md) link the number of new listings to the mood of private investors. [Baker and Wurgler](../literature/baker-wurgler-investor-sentiment.md) treat young and volatile stocks as the ones that mood moves most.
- **The market.** The beta is near 2, and the second fall came while `SPY` lost 10.8%. But that beta explains less than half of the 48.8%.

**Papers with an open issue and no review yet.** The two lines come from memory of the titles, and not from a reading.

- **#4924:** Ritter (1991), on the returns of new listings in the years after they list.
- **#1372:** Field and Hanka (2001), on the end of the lock-up. Our data doesn't hold the date for `PS`.

## 6. What the project knows

Two strategies have `PS` in their universe, both through the basket `new-listings`. They sell a new stock short from day 100 to day 200 after its listing, with a hedge.

| Strategy | Return a year | Bills | Largest loss | Verdict |
| --- | ---: | ---: | ---: | --- |
| `new-listings-short` | 4.9% | 2.6% | 33.4% | candidate |
| `new-listings-short-drift` | 5.1% | 2.6% | 30.8% | candidate |

The returns run from 1992 to 2026. They are net of costs and before tax.

**Both rules leave `PS` out.** They skip a stock that costs more than 20% a year to borrow, and the fee here was 35.6%. The limit saved them from a loss:

| From 2026-08-07 to 2026-11-16 | Return |
| --- | ---: |
| `PS` | +20.8% |
| `IWM` | −9.3% |
| `QQQ` | −8.4% |

A short would have lost on the stock, on the hedge and on the fee. This is one case, seen after the fact, so it doesn't show that the limit is right.

The portfolio `fifteen-sources-new-listings` holds `new-listings-short-drift`, and its verdict is "paper trade". It has never held `PS` either.

**Earlier draws:** none chose `PS`. `draw-1229231103`, this one, is the first. The nearest reports are on other young stocks, such as [GEV](GEV.md).

## 7. This quarter

### The quarter's news

The quarter runs from 2026-10-01 to 2026-12-28. `PS` lost 31.6% from the close of 2026-09-30, while `SPY` lost 3.2% and `PSUS` gained 0.6%. This run read no news, so it gives only the events that the datasets hold. The returns by session come from `scripts/ticker_news.py`.

**Results for the third quarter.** The 8-K reached the SEC on 2026-11-02 at 16:30 New York time, after the close. So the session of 2026-11-03 took the news.

- **Against the analysts:** earnings per share were about 8% below the consensus (`alpha-vantage-earnings`). The two earlier reports were above it.
- **As filed:** the diluted figure is a loss of $0.05 a share. The analysts' figure leaves some costs out, so the two don't match.
- **Revenue:** $56.6 million, down 14% from a year before.
- **The market's answer:** +0.09% that day, against +0.30% for `SPY`. The stock then rose 13.2% on the day after.

**The largest moves have no dated cause in our data:**

| Session | What our data holds | Return | Less `SPY` |
| --- | --- | ---: | ---: |
| 2026-10-06 | The highest close | +8.89% | +8.34% |
| 2026-10-13 | Nothing dated | −12.12% | −12.11% |
| 2026-11-04 | The second session after the results | +13.20% | +11.55% |
| 2026-11-10 | Nothing dated | −14.92% | −14.55% |
| 2026-11-19 | A fall with the market, on 2.0 million shares | −9.26% | −7.30% |
| 2026-11-20 | A fall with the market | −8.77% | −5.13% |
| 2026-12-01 | Nothing dated | +12.50% | +11.66% |
| 2026-12-10 | A fall with the market | −7.82% | −4.88% |
| 2026-12-11 | 5.9 million shares, the most of any day | +2.19% | +1.94% |
| 2026-12-17 | A rise with the market | +11.09% | +7.79% |
| 2026-12-21 | Nothing dated | +8.18% | +7.62% |

The volume of 2026-12-11 was more than 11 times the quarter's median, and the price hardly moved. That fits a large trade agreed in advance, or a fund that had to buy. Our data can't say which. `PSUS` traded its usual volume that day.

**Sentiment:** not known. `gdelt` has no mention of this ticker, which joined the registry on 2026-12-30. So there are no earlier quarters to compare.

### Ahead

- **The next results:** the last two came on 2026-08-12 and 2026-11-02, both after the close. A report in February 2027 is likely. It would be the first for a full year as a listed company. Our sources give no date.
- **The next dividend:** the ex-dates so far were 2026-07-13 and 2026-10-09, so mid-January 2027 is likely. Our sources show no declaration.
- **More shares for sale:** the holders from before the listing may be free to sell, or may become free. The dates are in the prospectus, which this run didn't read.
- **The first anniversary:** the end of April 2027 is after this window. From then on, a rule that needs a year of prices can read `PS`.

## 8. Ideas

**Hindsight.** Each idea comes after a read of the whole history to 2026-12-28. The first, second and fourth count as trials in the family of `new-listings-short`.

- **Hold new stocks that are too dear to short.** From day 100 to day 200, buy each stock in `new-listings` with a fee above 20% a year. Hedge it by selling `IWM` and `QQQ` short. Those are the ones that `new-listings-short` skips, and `PS` rose in that window. Source: section 6. The literature points the other way, because a dear fee usually goes with a price that is too high. Refuted if the hedged return is not above 0 by two standard errors after costs. `data_through: 2026-12-28`.
- **Test the limit on the fee.** Run `new-listings-short-drift` with limits of 10%, 20% and 40% a year, and charge each stock its own fee. It asks whether the dear stocks fall by more than they cost. Source: [D'Avolio](../literature/market-for-borrowing-stock.md) and section 6. Refuted, as a better rule, if no limit beats 20% after the deflated Sharpe ratio counts all three. `data_through: 2026-12-28`.
- **Follow an insider who buys at the listing.** The signal is a Form 4 with an officer's open-market purchase of $1 million or more, in a stock's first ten sessions. Buy that stock in `new-listings` at the next close. Hold it for 120 sessions, with a hedge in `IWM` and `QQQ`. Source: section 2. `PS` had such a purchase, and it rose 52% in the week after the filing, so the example flatters the idea. It needs `sec-insiders` for each stock in the basket. Refuted if the hedged return is not above that of the basket's other stocks over the same days, after costs. `data_through: 2026-12-28`.
- **Size a young stock by its recent moves.** The size of moves persists for about a week here (0.309 at five days) and is gone after a month. For the shorts of `new-listings-short-drift`, set each entry's size from the volatility of the last 10 sessions in place of a fixed 5%. Source: section 4. Refuted if the Sharpe ratio does not beat that of the fixed size after costs. `data_through: 2026-12-28`.
