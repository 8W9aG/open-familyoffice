---
ticker: HSH
written: 2026-12-10T18:33:00Z
quarter: 2026Q4
data_through: 2012-06-27
driver: ""
summary: >-
  The common stock of Sara Lee, a US maker of packaged food, which became The Hillshire Brands
  Company when it spun off its coffee and tea business in June 2012. Our copy holds only the
  Sara Lee years, from 1999-11-01 to 2012-06-27, and stops before the spin-off. It misses the
  Hanesbrands spin-off of 2006 and appears to double the dividends before September 2006, so its
  total return is wrong in both directions.
sources:
  - https://www.sec.gov/Archives/edgar/data/23666/000119312506188814/d8k.htm
  - https://www.sec.gov/Archives/edgar/data/23666/000119312512295170/d377100d8k.htm
  - https://www.sec.gov/Archives/edgar/data/23666/000119312512392647/d373496d10k.htm
  - https://www.sec.gov/Archives/edgar/data/23666/000119312514332209/d784260d8k.htm
  - https://en.wikipedia.org/wiki/Hillshire_Brands
  - https://en.wikipedia.org/wiki/Sara_Lee_Corporation
  - "Cusatis, P. J., Miles, J. A., & Woolridge, J. R. (1993). Restructuring through spinoffs: The stock market evidence. Journal of Financial Economics, 33(3), 293-311."
  - "Cohen, L., & Frazzini, A. (2008). Economic Links and Predictable Returns. Journal of Finance, 63(4), 1977-2011."
---

## 1. What it is

`HSH` is the registry's name for the common stock of Sara Lee Corporation (SEC CIK 23666), later The Hillshire Brands Company. The company made packaged food, mostly meat and bakery goods in its last years. It traded on the NYSE in US dollars as SLE until 2012-06-28, and as HSH from 2012-06-29 (Hillshire Brands, Wikipedia). **It cannot be traded now.** The registry keeps it so that the S&P 100 strategies can hold Sara Lee while it was a member (#1352). `membership.ALIASES` maps the old symbol SLE to `HSH`, because the CIK did not change.

**Three changes to what the share was.**

- **Hanesbrands, 2006.** Sara Lee spun off its branded apparel business of the Americas and Asia as Hanesbrands Inc. on 2006-09-05. Holders received 1 share of Hanesbrands for every 8 shares of Sara Lee that they held at the close on 2006-08-18 (Form 8-K, 2006-09-11). In the same year, Sara Lee reported seven more businesses as discontinued, such as US retail coffee and European apparel. It sold most of them in fiscal 2006 (same 8-K).
- **The coffee and tea business, 2012.** On 2012-06-28, Sara Lee distributed shares of its international coffee and tea business (CoffeeCo), one for each Sara Lee share. The holders of record at the close on 2012-06-14 received them. CoffeeCo then paid a special dividend of $3.00 a share, and merged into D.E MASTER BLENDERS 1753 N.V., which trades in Amsterdam. Before the open on 2012-06-29, Sara Lee did a 1-for-5 reverse split and changed its name to The Hillshire Brands Company (Form 8-K, 2012-07-05).
- **Tyson Foods, 2014.** Hillshire Brands agreed on 2014-07-01 to merge with Tyson Foods. Tyson's tender offer paid $63.00 a share in cash, and the merger closed on 2014-08-28. On that day, Hillshire asked the NYSE to remove the shares from listing (Form 8-K, 2014-09-04). Before that, Hillshire had agreed to buy Pinnacle Foods. Pilgrim's Pride and then Tyson bid for Hillshire, and Hillshire ended the Pinnacle agreement with a break payment of $163 million (Hillshire Brands, Wikipedia).

**Business.** The `sec-xbrl` figures for fiscal 2011, the last full year before the coffee spin-off, give net income of about $1.3 billion. After the spin-off, revenue was about $4 billion a year from fiscal 2012 to 2014. The company had 593.4 million shares outstanding on 2012-03-31. At the last close of $18.63, that count was worth about $11.1 billion, with the coffee business still inside.

**Venue, liquidity and costs.** The regular NYSE session was 09:30 to 16:00 Eastern Time. The median day of the last 252 bars traded 10.8 million shares, or $211 million. Under `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`), a backtest pays $0.005 a share, with a $1.00 minimum: about 2.7 basis points at $18.63. The registry has no quoted spread for `HSH` (`open_familyoffice/costs/quotes.py`), so the harness estimates one from daily ranges (`open_familyoffice/costs/spreads.py`).

**Tax (`open_familyoffice/costs/tax.py`).** A backtest that holds `HSH` applies each regime's rules for shares, as for any US stock:

- **US:** first in, first out, with the wash-sale rule.
- **UK:** share matching, with Section 104.
- **Australia:** the 50% discount after 12 months.
- **New Zealand:** trading gains are income.
- **UAE:** no personal tax on gains.

Dividends pay the model's US withholding. The harness does not model a spin-off. It gives no Hanesbrands or D.E MASTER BLENDERS 1753 shares to a holder, and it does not model the tax on them.

## 2. Who runs it

Not yet researched, see #2434. The next renewal of this report fills in this section.

## 3. The data

The price source is `alpha-vantage-prices`, symbol `HSH@..2012-06-27`: 3,185 daily bars from 1999-11-01 to 2012-06-27. Four more datasets name the company.

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `alpha-vantage-prices` | Daily bars, with an adjusted close | Ends before the 2012 spin-off. Misses the 2006 spin-off. Doubles the dividends before September 2006. |
| `sec-edgar` | Events from filings, such as results (8-K Item 2.02) | Starts on 2004-10-04 |
| `sec-xbrl` | Fundamentals as filed | Values from fiscal 2008. Mixes values from before and after the reverse split. |
| `index-history` | S&P 100 membership | Shows a member from 2008-12-02 to 2012-09-23 |
| `sec-insiders` | Daily sums of insider trades on Form 4 | The local store has no series for CIK 23666 |

- **The end of the series.** The registry cuts the symbol at 2012-06-27, "before a bad bar" (`registry/README.md`). So the store has no bar for 2012-06-28, the last day of the old Sara Lee share, and nothing after the 1-for-5 reverse split. The 26 months of Hillshire Brands, to the Tyson merger, are not in the store. A strategy that held Sara Lee on 2012-06-27 sees the price stop. This report did not check what the harness does with a held ticker that has no more bars.
- **A member with no prices.** `index-history` shows `HSH` as a member until a revision of 2012-09-23. So for about three months, the store has a member with no prices.
- **The Hanesbrands spin-off is not in the adjusted close.** The bar of 2006-09-06 shows −11.39% on both the close and the adjusted close. It is the first bar after the distribution of 2006-09-05. The ratio of the adjusted close to the close does not change that day. So the series counts the value of the Hanesbrands shares as a loss. The true return of a holder that day was the price change plus one-eighth of a Hanesbrands share. The registry has no Hanesbrands series, so this report did not compute it.
- **The dividends before September 2006 look doubled.** The ratio of the adjusted close to the close changes on 51 days, about once a quarter. From each change, this report computed the dividend that the adjustment implies. From 2006-09-11 to 2012, the implied sums are $0.43 for 2008, $0.45 for 2009 and $0.46 for 2011. The `sec-xbrl` dividends per share are $0.42 for fiscal 2008, $0.44 for fiscal 2009 and $0.46 for fiscal 2011, so these agree. Before 2006-09-11, the implied sums are $1.10 for 2000, $1.37 for 2003 and $1.60 for 2005, at prices of $15 to $24. They are yields of 6% to 8% a year. Each quarter's step is about twice the size of a step after the spin-off at the same price. This report did not read a source for the dividends that Sara Lee paid before fiscal 2008. So it does not say that the steps are wrong, but they look about twice too large. If they are, the adjusted return before September 2006 is too high by about the dividend yield, about 3% to 4% a year. Two small steps, on 2003-09-04 and 2007-06-06, have no explanation in this report.
- **The two faults work against each other.** The numbers block's return of 2.07% a year mixes a loss that did not happen (the Hanesbrands bar) with dividends that look too large. Neither the price return nor the total return of the series is the return that a holder earned.
- **Fundamentals before and after the reverse split.** `sec-xbrl` keeps each filing's values. The 10-K for fiscal 2012 restates the earlier years for the coffee spin-off and for the 1-for-5 reverse split. So fiscal 2011 has diluted EPS of $2.06 from the 10-K of 2011, and $10.11 from the later 10-Ks. Its dividends per share are $0.46 and $2.30. The shares outstanding fall from 593.4 million on 2012-03-31 to 122.0 million on 2012-08-31. Fiscal 2010 and 2011 also appear with two period ends each, such as 2010-06-30 and 2010-07-03. A rule that reads the value known at each date sees the restated values only from 2012-09. A rule that reads the latest value sees EPS five times too large for the Sara Lee prices.
- **Earnings events.** `sec-edgar` has 61 events for CIK 23666, from 2004-10-04 to 2014-09-08. Of these, 51 are Item 2.02. Most quarters have one, filed between 11:00 and 13:00 UTC, before the open. Some quarters have two, such as 2006-02-02, 2006-08-08, 2010-01-28 with 2010-02-04, and 2011-01-27 with 2011-01-28. This report did not read the second filing of each pair. Some rules, such as `pead-sp100-sue`, pair each Item 2.02 with that quarter's EPS, so they can pair it with the wrong date.
- **Missing sessions.** None. The series has a bar on each day that `SPY` has one. The longest gap is from 2001-09-10 to 2001-09-17, when the US exchanges closed after the attacks of 11 September.
- **Survivorship.** `HSH` is in the registry because Alpha Vantage still has the Sara Lee prices (#1352). Sixteen other departed members of the S&P 100 have no prices.

**What our copy cannot show, and better sources:**

- **Prices with each distribution** (CRSP, paid, high): one total return series to the Tyson merger. It includes the two spin-offs, the special dividend and the reverse split.
- **Dividends before fiscal 2008** (Exhibit 13 of each Sara Lee 10-K, free, high): the amounts that the steps of the adjusted close must match.
- **Hillshire Brands prices, 2012-06-29 to 2014-08-28** (any daily source with delisted stocks, paid, medium): the 26 months that the store lacks.
- **Insider trades** (`sec-insiders` for CIK 23666, free, low): a pull of the series that the registry names.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py HSH`, through 2012-06-27. They describe the past and test nothing. The faults in section 3 change the return.

- **Return and risk:** the series returned 2.07% a year, at a volatility of 27.47%. Its Sharpe ratio over bills was 0.13 ± 0.28.
- **Largest loss:** 66.62%, from 2005-01-24 to 2009-03-09. The recovery took 687 days from that low, to early 2011. The unadjusted Hanesbrands bar of 2006 makes the loss too deep.
- **Shape:** the skew is −0.05 and the kurtosis 11.64, against 3 for a normal distribution. The tail exponents are 2.21 ± 0.18 for losses and 2.59 ± 0.21 for gains. So the loss tail is heavier.
- **Autocorrelation:** returns show −0.038 at lag 1, −0.040 at lag 5 and −0.042 at lag 21, with a standard error of 0.018. Each is about 2 standard errors below zero, and small. Absolute returns show 0.274, 0.222 and 0.203, so volatility clusters strongly.
- **Calendar:** Tuesday has the highest daily mean (+0.153% ± 0.065%), and Monday the lowest (−0.028% ± 0.065%). October has the highest monthly mean (+0.202% ± 0.147%) and January the lowest (−0.251% ± 0.107%). These are the extremes of 17 means. January is about 2.3 standard errors below zero, which is what the lowest of 17 means can show by chance.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent. The daily mean was +0.103% ± 0.044% in condition 1, −0.065% ± 0.059% in condition 2, +0.070% in condition 3 and −0.016% in condition 4. The daily standard deviation rose from 1.523% to 1.922%.
- **Benchmarks:** the correlation with SPY is 0.477, with a beta of 0.60 ± 0.04. With AGG it is 0.002, and with GLD 0.020. People buy packaged food in a recession too, so a beta below 1 is what a defensive stock shows.
- **Dependency graph:** the latest build has no usable edge.

**The largest moves.** The table has the ten worst and the ten best returns of the adjusted close. "Item 2.02" means that `sec-edgar` has a results filing on that day, before the open. The events happened at the same time as the moves. This report did not test that they caused them, and it read no source about why the price moved. "Not checked" means that it read no source for that day.

| Date | HSH | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2008-11-05 | −14.00% | −4.20% | Item 2.02: results for the quarter to September 2008 |
| 2006-09-06 | −11.39% | −0.88% | The first day after the Hanesbrands distribution (section 3). Not a loss to a holder. |
| 2008-10-07 | −10.70% | −4.48% | The crash of October 2008 |
| 2009-08-12 | −10.00% | +1.07% | Item 2.02: results for fiscal 2009 |
| 2003-04-24 | −9.83% | −0.89% | Not checked |
| 2008-10-10 | −8.84% | −2.43% | The crash of October 2008 |
| 2008-10-15 | −8.81% | −9.84% | The crash of October 2008 |
| 2005-01-25 | −8.22% | +0.28% | Item 2.02: results for the quarter to December 2004 |
| 2008-10-09 | −8.12% | −6.98% | The crash of October 2008 |
| 2009-03-05 | −7.36% | −4.08% | The market's fall to its low of March 2009 |
| 2012-03-02 | +7.06% | −0.30% | Not checked |
| 2008-11-13 | +7.07% | +6.23% | The market rally of 2008-11-13 |
| 2010-10-04 | +7.22% | −0.75% | Not checked |
| 2008-11-24 | +7.75% | +6.93% | The market rally of 2008-11-24 |
| 2000-05-03 | +7.80% | −2.34% | Not checked |
| 2002-10-09 | +7.89% | −2.82% | Not checked |
| 2008-10-13 | +11.47% | +14.52% | The rally of 2008-10-13 |
| 2008-10-28 | +12.16% | +11.69% | The rally of 2008-10-28 |
| 2000-03-16 | +13.11% | +4.67% | Not checked |
| 2008-10-17 | +13.12% | −0.60% | Not checked |

Three of the ten worst days were results days, and one was the spin-off. Most of the rest came in the crash of late 2008. The calendar returns on the adjusted close were −36.8% in 2008, +30.4% in 2009, +48.3% in 2010 and +10.8% in 2011. The high of the last 252 bars was $22.32 on 2012-05-02, and the low was $15.98 on 2011-10-03.

## 5. What drives it

1. **Restructuring.** From 2005 to 2012, Sara Lee sold or spun off most of what it had owned, so the share changed what it was. Wikipedia says that the company began a plan in February 2005 to focus on food, beverages and household and body care. The plan was to dispose of about 40% of its revenue. Hanesbrands left in 2006, the coffee and tea business in 2012, and the rest went to Tyson in 2014 (section 1). Each step changed the share more than the price series shows.
2. **Spin-offs and takeovers.** Cusatis, Miles and Woolridge (1993) report that parents and spun-off firms earn more than matched firms for up to three years after a spin-off ([review](../literature/spinoff-returns.md)). The excess comes from the firms that are taken over afterwards. Hillshire Brands, the parent after the coffee spin-off, was taken over 26 months later. That is one case, and our copy has none of its prices.
3. **Food costs and the consumer.** A meat and bakery business pays for meat, grain and energy, and it sells to grocers. Results days moved the share by up to 14% (section 4). This report read no source for why each result moved the price.
4. **The economy.** The beta to SPY was 0.60, but the share still fell with the market in October 2008.
5. **Rivals and suppliers.** Other packaged-food firms, such as `CPB` and `KHC`, sell to the same grocers. Tyson, a supplier of meat, bought Hillshire. News about one firm can be news about another.

**Literature.** Reviews that the project has:

- [Restructuring through spinoffs](../literature/spinoff-returns.md): returns of parents and spun-off firms after a spin-off.
- [Post-earnings drift](../literature/post-earnings-drift.md): prices move in the direction of an earnings surprise for weeks after it.
- [Event studies](../literature/event-studies.md): the method to measure a return around a dated event, such as the results days in section 4.
- [Merger arbitrage risk](../literature/merger-arbitrage-risk.md): the returns of targets in announced deals. The Tyson offer for Hillshire was one such deal.

Papers with open issues and no review yet:

- **#2197:** Desai and Jain (1999) on the performance of firms after a spin-off that makes them more focused.
- **#2196:** Abarbanell, Bushee and Raedy (2003) on the price pressure when institutions sell the shares of a spun-off firm.
- **#2320:** Cohen and Frazzini (2008) report that prices are slow to include news about a firm's economic links.

## 6. What the project knows

Fifteen strategies have `HSH` in their universe. None trades it alone, so no verdict below is about Sara Lee itself. All of them hold a stock only while it is an S&P 100 member as known then. `index-history` shows `HSH` as a member from 2008-12-02, and the prices stop on 2012-06-27. So only the strategies that start before mid-2012 could hold it. The table gives their net results in `backtests/`.

| Strategy | Start | Net return a year | Net Sharpe | Verdict |
| --- | --- | ---: | ---: | --- |
| `accruals-sp100` | 2009-10 | 22.1% | 0.99 | paper trade |
| `gross-profitability-sp100` | 2010-01 | 14.0% | 0.76 | candidate |
| `pead-sp100-sue` | 2011-11 | 13.6% | 0.68 | candidate |
| `asset-growth-sp100` | 2010-01 | 13.5% | 0.66 | candidate |
| `sp100-momentum-12-1` | 2009-01 | 13.7% | 0.60 | candidate |
| `greenwald-epv-sp100` | 2011-04 | 8.7% | 0.46 | candidate |
| `piotroski-f-score-sp100` | 2010-07 | 2.7% | 0.21 | **rejected** |
| `pead-sp100-next-announcement` | 2011-11 | 1.1% | 0.09 | **rejected** |
| `piotroski-f-score-long-short-sp100` | 2010-10 | 1.6% | none | **rejected** |
| `piotroski-f-score-5-vs-4-long-short-sp100` | 2010-10 | −4.9% | −0.33 | **rejected** |
| `sp100-weekly-reversal` | 2008-12 | −45.0% | −3.59 | **rejected** |

- **The four Graham strategies** (`graham-defensive`, `graham-defensive-count`, `graham-defensive-eight` and `graham-record-yield-momentum`) start in 2016. They are all **rejected**, and none of them can hold `HSH`.
- **The fundamental rules** (`accruals-sp100`, `asset-growth-sp100`, `gross-profitability-sp100`, the Piotroski rules and `greenwald-epv-sp100`) read `sec-xbrl`. Up to 2012-06-27 they see only the values from before the reverse split, so the split does not hurt them. The restated fiscal years with two period ends (section 3) can give a growth rule two values for one year.
- **The momentum and reversal rules** read the adjusted close. After 2008-12, it has none of the faults of section 3, so these rules see Sara Lee correctly while it was a member.
- **The records do not show** if any of these strategies held `HSH`. They also do not show what happened to a position at the end of the series.

**Portfolios.** `equities-quarterly-invvol` holds `graham-defensive` and is a candidate. `equities-daily-four-rules-hrp` holds `pead-sp100-sue` and is **rejected**.

**Earlier draws.** No earlier draw names `HSH`. `draw-1210182729`, this one, is its first research draw.

## 7. This quarter

`HSH` stopped trading when Tyson's merger closed on 2014-08-28, and the store stops on 2012-06-27. So no market event can change the series from 2026-12-10 to the end of 2027Q1 (2027-03-31).

- **The series is final.** Alpha Vantage can still change the old bars. A new pull that adjusts the Hanesbrands bar or corrects the early dividends changes the numbers block.
- **`index-history` can change.** A new revision of the Wikipedia article can move the dates of membership in section 3.
- **The next report.** This report goes stale after 2026Q4. A renewal should check only the data faults of section 3, and whether the registry has a source with the Hillshire Brands prices.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history. So a test counts as a trial and splits at `data_through`. The history of `HSH` ends on 2012-06-27, so a split at that date leaves the test only the other members' later data.

- **Find the unadjusted distributions in the S&P 100 prices.** This is a check of the data before it is a strategy. For each departed member that reads `alpha-vantage-prices`, list each day with a fall of more than 8%. Keep the days where the ratio of the adjusted close to the close does not change. Match them to 8-K Item 2.01 events in `sec-edgar`. The Hanesbrands bar of 2006-09-06 is one such day, and Sara Lee filed its Item 2.01 on 2006-09-11. Then rerun the S&P 100 strategies whose windows include those days, as new trials. Source: section 3 of this report. Refuted, as a cause of bias, if no strategy's net Sharpe ratio moves by more than its standard error. `data_through: 2012-06-27`.
- **Hold S&P 100 parents after a spin-off.** Each day, hold in equal shares the S&P 100 members that completed a spin-off (8-K Item 2.01 with a distribution) in the last 12 months. Hold bills when none qualify. Sara Lee qualified twice, from 2006-09 and from 2012-06. Source: Cusatis, Miles and Woolridge (1993), [review](../literature/spinoff-returns.md). They found the parent's excess return mostly in parents that were taken over later. It needs the prices after each distribution, which `HSH` lacks after 2012-06-27. It also needs a way to tell a spin-off from a sale in the Item 2.01 events. Refuted if the net return a year does not beat 1/N of the same members after costs, or if it fails StepM. `data_through: 2012-06-27`.
- **Do not trust a dividend yield from the adjusted close before 2007.** This is a check, not a strategy. Compute each departed member's implied dividends from the steps of its adjusted close, as section 3 does. Compare them with `sec-xbrl` dividends per share where both exist. Sara Lee's steps agree with `sec-xbrl` from fiscal 2008 and look about twice too large before September 2006. Source: section 3 of this report. Refuted, as a fault of the source, if Sara Lee's annual reports give dividends before 2006 that match the steps. `data_through: 2012-06-27`.
