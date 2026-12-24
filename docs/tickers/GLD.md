---
ticker: GLD
written: 2026-12-11T22:30:00Z
quarter: 2026Q4
data_through: 2026-12-10
driver: ""
summary: >-
  SPDR Gold Shares, a US trust that holds allocated gold bars in London and values its shares at
  the LBMA Gold Price PM. Our copy has daily and hourly bars from the fund's first day in 2004.
  Gold grew about as fast as US stocks over that span with almost no correlation to them, but it
  fell by almost half from 2011 to 2015 and has fallen by about a third since its peak in January
  2026. Most rules that time it gave up more return than the drawdown they saved.
sources:
  - https://www.ssga.com/us/en/intermediary/etfs/spdr-gold-shares-gld
  - https://files.spdrgoldshares.com/spdr-cms/2025-10/GLD_Prospectus_10042022_as_filed.pdf
  - https://www.ssga.com/library-content/products/fund-docs/etfs/us/tax-documents/gld-faq.pdf
  - https://www.bullionvault.com/gold-news/gold-price-news/gold-fed-silver-11-month-low-102920261
  - https://247wallst.com/investing/2026/11/18/gold-is-at-a-14-month-low-as-traders-bet-on-more-fed-hikes/
  - https://www.kitco.com/news/article/2026-12-09/gold-jumps-nearly-2-silver-surges-over-4-after-fed-rate-hike-kitco-pm
  - "Registry dataset yahoo-finance, series GLD (daily bars with adjusted closes, 2004-11-18 to 2026-12-10)"
  - "Registry dataset alpha-vantage-intraday, series GLD (hourly bars of the regular session, from 2004-11-18)"
  - "Registry dataset gdelt (no GLD series; registry/datasets/gdelt.yaml)"
  - registry/tickers/GLD.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
---

## 1. What it is

`GLD` is SPDR Gold Shares, the shares of the SPDR Gold Trust (`registry/tickers/GLD.yaml`). The trust holds gold bars and nothing else. Its objective is "for the Shares to reflect the performance of the price of gold bullion, less the expenses of the Trust's operations" (prospectus, 2022-10-04). It is not an investment company under the Investment Company Act of 1940, and the Commodity Exchange Act does not regulate it (issuer page, 2026-12-11). It holds no futures, so it has no roll and no contango, unlike the commodity futures that `commodity-futures-facts` reviews ([review](../literature/commodity-futures-facts.md)).

**How it holds and values gold.** The prospectus of 2022-10-04 says that all the trust's gold is allocated London Good Delivery bars, held by the custodian in its vault. The issuer's page names two custodians, HSBC Bank plc and, from 2022-12-06, JPMorgan Chase Bank, N.A. The trustee values the gold at the LBMA Gold Price PM. That auction starts at 3:00 PM London time, which is 10:00 or 11:00 AM in New York. The trust adopted that price on 2015-03-20, when it replaced the London PM Gold Fix (issuer page). So the fund's NAV is set hours before the 16:00 close that our daily bars give. Authorized participants create and redeem shares only in baskets of 100,000 shares, against gold (prospectus).

**Size and fee.** On 2026-12-10 the trust held $124.4 billion, with 362.90 million shares and a NAV of $342.90 a share (issuer page). The close in our store that day was $338.14. The only recurring fixed expense is the sponsor's fee, 0.40% a year of the daily NAV (prospectus). The trust sells gold to pay it, so the gold behind each share falls over time (issuer page). Section 2 names the sponsor, the trustee and the marketing agent.

**Venue, hours and costs.** The shares list on NYSE Arca in US dollars, and the registry marks the venue as regulated. The prospectus says the shares regularly trade until 8:00 PM New York time, but our bars hold only the regular session, 09:30 to 16:00. The median day of the last 252 bars in the store traded about 9.4 million shares, or about $3.7 billion. `registry/tickers/GLD.yaml` gives a quoted spread of 1 basis point from 2024-01-01, checked on 2026-12-01. Before 2024 the harness estimates the spread from the bars' ranges. The fee model is `ibkr-us-stocks` (`open_familyoffice/costs/costs.py`): $0.005 a share with a $1.00 minimum. At $338.14 that is about 0.15 basis point a share, so the spread is most of the cost of a trade.

**Tax (`open_familyoffice/costs/tax.py`).** The trust pays no dividends, so all of a holder's return is a gain.

- **US (2026):** the trust is a grantor trust, so the tax law treats the holder as the owner of the gold. A gain on shares held more than a year is a gain on a collectible (FAQ, January 2026, and prospectus). The maximum rate on it is 28%, not the 20% on most long-term gains. Each sale of gold to pay the fee is also a small taxable sale for the holder (FAQ). `open_familyoffice/costs/tax.py` taxes `GLD` like a share, at the ordinary long-term rate. So it charges too little tax on a holder who keeps the fund for more than a year. #2739 asks for the fix. On gains held a year or less, the law and the model both use the income rate.
- **UK (2026/27):** same-day, 30-day, then Section 104 matching, with a GBP 3,000 exemption. The model has no rule for offshore funds.
- **Australia (2026-27):** first in, first out, with the 50% discount after 12 months.
- **New Zealand (2026-27):** trading gains are income. A book of foreign shares over NZD 50,000 at cost is under the FIF rules (`open_familyoffice/costs/nz_fif.py`).
- **UAE (2026):** no personal tax on gains. With no dividends, there is no withholding to lose.

## 2. Who runs it

`GLD` is a fund, so this section names its sponsor and its service providers. The issuer's page gives these names on 2026-12-11:

- **Sponsor:** World Gold Trust Services, LLC.
- **Trustee:** The Bank of New York Mellon.
- **Custodians:** HSBC Bank plc and JPMorgan Chase Bank, N.A.
- **Marketing agent:** State Street Global Advisors Funds Distributors, LLC.

The trust tracks no index that a provider sets: its benchmark is the LBMA Gold Price PM, which the ICE Benchmark Administration runs (prospectus, 2022-10-04). The trust has no portfolio manager who chooses what to hold. This run read no Form 10-K, so it gives no officers of the sponsor.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars and adjusted closes, from 2004-11-18 | The close is at 16:00 New York, not the LBMA price that sets the NAV |
| `alpha-vantage-intraday` | Hourly bars of the regular session, from 2004-11-18 | No bars after 16:00, though the shares trade until 20:00 |
| `gdelt` | No series for `GLD` | `gdelt` matches only equity tickers' names, so it has no news count for gold |

- **History:** 5,550 daily bars from 2004-11-18 to 2026-12-10, with no gap over 7 days. The longest gap is 5 days, from 2006-12-29 to 2007-01-03, over the New Year holiday.
- **Prices:** the trust pays no dividends, so the close and the adjusted close are the same. The fee is in the price, as a slow fall in the gold behind each share.
- **Survivorship:** the fund exists for the whole sample, so its own history has no survivorship bias.
- **Timing:** each daily bar is the 16:00 close. The NAV uses the LBMA PM price, which is known by about 10:00 to 11:00 in New York. A rule that compares the close with the NAV needs the NAV, which the store does not hold.
- **Spreads:** the registry's 1 basis point holds only from 2024-01-01. Before that the harness estimates the spread from the bars' ranges, which overstates the cost of so liquid a fund (#1871).

**What our copy cannot show, and better sources:**

- **The trust's ounces held and shares outstanding each day** (the issuer's daily holdings file, free, high): flows into the fund measure investment demand for gold. No strategy can read them now.
- **The LBMA Gold Price AM and PM** (ICE Benchmark Administration, paid, medium): they would give the fund's NAV. They would also show the gap between London and New York prices.
- **Bars after 16:00 and before 09:30** (Polygon.io, paid, medium): gold trades nearly all day around the world. These hours hold much of its move on US data days.
- **Central bank gold purchases** (World Gold Council, free with registration, medium): section 5 gives this channel.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py GLD` through 2026-12-10, and the yearly returns from the same store. They describe the past and test nothing.

- **Return and risk:** the fund returned 9.64% a year, at a volatility of 18.36%. Its Sharpe ratio over bills was 0.49 ± 0.21. From 2004-11-18 to 2026-12-10 the price grew 7.6 times.
- **Largest loss:** 45.56%, from the peak of 2011-08-22 to the low of 2015-12-17. The recovery took 1,685 days from that low, into 2020. The fund now stands 31.8% below its closing peak of $495.90 on 2026-01-29.
- **Shape:** the skew is −0.31 and the kurtosis 9.24, against 3 for a normal distribution. The tail exponents are 2.74 ± 0.16 for losses and 3.29 ± 0.20 for gains, so the loss tail is the heavier.
- **Autocorrelation:** at lags 1, 5 and 21 the daily return shows −0.019, +0.004 and +0.003, against a standard error of 0.013. So a day's move tells almost nothing about the next. Absolute returns show 0.136, 0.170 and 0.142, so volatility clusters, but less than in equity funds such as [SPYD](SPYD.md).
- **Calendar:** Friday has the highest daily mean (+0.105% ± 0.036%) and Monday the lowest (+0.009% ± 0.035%). January has the highest monthly mean (+0.179% ± 0.056%) and June the lowest (−0.033% ± 0.054%). These are the extremes of 17 means, so they are not evidence of a pattern.
- **Market conditions:** condition 1 is the calmest and condition 4 the most turbulent, by `VIXCLS` and `T10Y2Y`. The daily mean was −0.003% ± 0.021% in condition 1 (41% of days) and +0.076% ± 0.023% in condition 2 (49%). It was +0.295% ± 0.198% in condition 3 (93 days) and +0.032% ± 0.071% in condition 4 (430 days). So gold did not lose in the turbulent days, unlike stocks, but its mean there was not reliably above zero either.
- **Benchmarks:** the correlation with `SPY` is 0.075, with a beta of 0.07 ± 0.03. With `AGG` it is 0.205 (beta 0.72 ± 0.07), and with `BTC-USD` 0.116. So gold moves more with bonds than with stocks, which fits the real-yield channel in section 5.
- **Dependency graph:** the latest build has no usable edge into `GLD`.

**Regimes and the largest moves.** The years split into four regimes:

- **2005 to 2012, the long rise:** gold rose in every year, by up to 30.5% in 2007. In 2008 it rose 4.9% while `SPY` fell 36.8%. Its best day was +11.29% on 2008-09-17, in the week after Lehman Brothers failed. Four of its ten best days and three of its ten worst fell from September to December 2008. So gold was volatile in that crash, but it ended the year higher.
- **2013 to 2015, the fall:** gold fell 28.3% in 2013, as `SPY` rose 32.3%. On 2013-04-15 it fell 8.78%, its second worst day. The drawdown that began in 2011 ended in December 2015.
- **2016 to 2023, a range:** gold rose 24.8% in 2020 and lost a little in 2021 and 2022.
- **2024 to 2026, the boom and the reversal:** gold rose 26.7% in 2024 and 63.7% in 2025, its best year in the sample. It peaked on 2026-01-29, and on 2026-01-30 it fell 10.27%, its worst day. It rose 6.36% on 2026-02-03. Up to 2026-12-10, 2026 is −14.7%, against +4.0% for `SPY`. Two of the ten worst days are in this regime, 2026-01-30 and 2025-10-21 (−6.43%).

Gold and `SPY` moved apart in most years. The years where gold most beat `SPY` were 2008, 2025 and 2007. It lagged most in 2013, 2021 and 2026.

## 5. What drives it

- **Real interest rates.** Gold pays no income, so the real yield on bonds is the income a holder gives up. This is the thesis of `gold-real-yield` and its family (section 6). Erb and Harvey's "The Golden Dilemma" (2013) studies this link and the real price of gold, and #1075 asks for its review. The fund's higher correlation with `AGG` than with `SPY` (section 4) fits the channel, and so does this quarter (section 7).
- **The dollar.** Gold is priced in dollars, so a rising dollar lowers its price in dollars. `gold-dollar-trend` and its revisions test this (section 6).
- **Safe-haven demand.** Gold may hold its value when stocks crash. Baur and Lucey (2010) separate a hedge (no correlation on average) from a safe haven (no correlation in a crash). #1079 asks for its review. The near-zero beta to `SPY` makes gold a hedge in that sense. The 2008 path, with high volatility but a gain for the year, is the case that the paper studies.
- **Investment flows.** Funds such as this one hold gold for their shareholders, so creations and redemptions move physical demand. The store has no flow data (section 3).
- **Hours.** Gold trades in London, New York and Asia. Blose, Gondhalekar and Kort (2018) study the split of gold's return between night and day, and #1165 asks for its review. `precious-metals-overnight-gld` tested the split (section 6).

Other open reviews touch gold too:

- Issue #2247: a 12-month moving-average rule on gold.
- Issue #2246: a rotation between `SPY` and `GLD` by their ratio.
- Issue #2252: a gold rule on GC futures, against random entries.

## 6. What the project knows

Every unit that trades or reads `GLD`, with its recorded verdict from `backtests/`, grouped by idea. Few gold-only units beat holding the fund on Sharpe, and most of those that cut its drawdown gave up more return.

- **Real yields (`gold-real-yield` family):** `gold-real-yield-shock-exit` is a **paper trade**. It holds `GLD` unless the 10-year TIPS yield rose more than 0.5 point in 20 days. It scored a Sharpe of +0.58 against the fund's +0.49, with a drawdown of 38% against 46%. A paper (`../../papers/gold-real-yield-shock-exit/README.md`) writes it up. The other members, `gold-real-yield` (20 days) and `gold-real-yield-12m` (252 days), were rejected.
- **The dollar (`gold-dollar-trend` family):** `gold-dollar-trend-dxy` and `gold-dollar-trend-long-dollar` are **candidates**. The first holds gold unless the dollar index rises and gold falls together. It scored +0.50 against +0.49. `gold-dollar-trend` itself, which holds gold only while the broad dollar falls, was rejected.
- **Real value:** `gold-real-value`, `gold-real-value-zscore` and `gold-real-value-dear` were rejected. Their rules on gold's price deflated by CPI cut the drawdown but earned less than holding the fund, from 2010.
- **Safe haven and stock shocks:** `gold-vix-safe-haven`, `gold-vix-safe-haven-hold15`, `gold-vix-safe-haven-spy-rotation`, `gold-out-after-stock-shock` and `gld-flight-after-spy-shock-hourly` were rejected. None found that gold earns more, or less, just after a stock shock.
- **Hours:** `precious-metals-overnight`, `precious-metals-overnight-gld` and `precious-metals-overnight-gld-selloff` were rejected. Overnight holding earned most of gold's return, but the units' scores did not pass the deflated Sharpe test after costs.
- **Gold against silver and other metals:** `gold-silver-ratio-hourly`, `gold-silver-ratio-hourly-close-at-mean`, `metals-etf-weekly-reversal`, `metals-etf-weekly-reversal-uptrend` and `metals-etf-weekly-shock-uptrend` were rejected.
- **Commodity baskets with `GLD` as one member:** the commodity momentum, trend, inflation, low-volatility, skewness and hourly units, such as `commodity-etf-trend-filter`, `commodities-in-inflation`, `commodities-etf-momentum` and `commodity-etf-intraday-momentum`, were all rejected. So were the long-only time-series momentum units across asset classes, such as `time-series-momentum-long-capped` and `time-series-momentum-etf`.
- **Portfolios:** `inverse-volatility-four-assets` is a **candidate**. The commodity portfolios, such as `commodities-hourly-minvar`, `commodities-daily-trend-vix-equal` and `gold-shock-fomc-hourly-hrp`, were rejected.

**Earlier draws.** This is the first research draw on `GLD`. In many of the rejected gold units, the rule cut the drawdown but missed part of gold's large up years. So it earned less than holding the fund.

## 7. This quarter

### The quarter's news

From 2026-10-01 to 2026-12-10 `GLD` fell 11.2%, from $380.84 on 2026-09-30 to $338.14. The news that moved it was about US interest rates, as the market came to expect more increases from the Fed.

- **2026-10-28 and 2026-10-29, the October FOMC and US data:** spot gold fell to $4,024 an ounce on 2026-10-29 (BullionVault, 2026-10-29). The article gives the cause as "Wednesday's Federal Reserve decision and Thursday's US economic data", with stronger growth and rising inflation. The decision came on Wednesday 2026-10-28. `GLD` fell 3.47% on 2026-10-30, 1.70 points more than `SPY`. No source read gives that day's own news.
- **2026-11-17, a 14-month low:** spot gold fell below $3,800 on the evening of 2026-11-17, after the close (24/7 Wall St., 2026-11-18). The article says it fell "mostly because of high yields and the strong dollar". St. Louis Fed President Musalem said that the economy would likely need "several" more increases. The next session to take it was 2026-11-18, when `GLD` fell 3.20%. It fell another 3.67% on 2026-11-20, 0.03 point more than `SPY`.
- **2026-12-09, the December FOMC:** the Fed raised its rate by 25 basis points, to 4.00% to 4.25%, by a unanimous vote. Spot gold rose 1.96%, to $3,832.10, in late trading, as Treasury yields fell after the announcement (Kitco, 2026-12-09). The decision came in the session, and `GLD` rose 2.35% that day.
- **2026-12-10:** `GLD` fell 4.13%, 1.20 points more than `SPY`, its largest fall of the quarter. No source read gives the cause.

The returns of these sessions come from `uv run python scripts/ticker_news.py GLD --event 2026-10-30 --event 2026-11-04 --event 2026-11-20 --event 2026-12-10`. On 2026-11-04 `GLD` rose 3.68%, 2.03 points more than `SPY`. No source read gives that day's news. **Sentiment:** not applicable. `gdelt` has no mention of `GLD`, because it matches only the names of companies.

The 24/7 Wall St. article gives gold's spot record as $5,594.82 on 2026-01-29, the day of the fund's closing peak in our store.

### Ahead

- **The FOMC:** the market expects more increases in 2027 (Kitco, 2026-12-09). `open_familyoffice/data/macro/fomc.py` does not yet hold the 2027 dates.
- **The fund:** the trust pays no distributions, has no rebalance and holds no futures, so it has no roll. The fee falls daily, at 0.40% a year.
- **The report:** this report goes stale after 2026Q4, and a later research draw renews it.

## 8. Ideas

Each idea is from this report's history, which runs to 2026-12-10. So each is in sample, and a strategy built from one counts as a trial in its family (section *Hindsight caution* of the `research-ticker` skill).

- **Gold out after a rise in the nominal rate.** Source: this quarter's news (section 7) and the paper trade `gold-real-yield-shock-exit`. Hold `GLD` unless the 2-year Treasury yield rose more than a set amount in 20 days, else bills. Refuted if its Sharpe after 2026-12-10 is not above the fund's, or if it does not beat `gold-real-yield-shock-exit` on the same span. It is a trial in the `gold-real-yield` family. data_through: 2026-12-10.
- **Fund flows as a signal.** Source: section 5, investment flows. Hold `GLD` while the trust's ounces held rose over the last 20 days, else bills. It needs the issuer's daily holdings file (section 3). Refuted if its Sharpe is not above the fund's after costs, from the first day of the flow data. data_through: 2026-12-10.
- **Gold as the hedge in a stock portfolio.** Source: Baur and Lucey (2010), #1079, and the near-zero beta to `SPY` in section 4. A portfolio of `SPY` and `GLD`, weighted by inverse volatility and rebalanced monthly, against `SPY` alone and against `inverse-volatility-four-assets`. Refuted if its Sharpe is not above `SPY`'s, or if its drawdown is not smaller. data_through: 2026-12-10.
- **The tax cost of a long hold.** Source: the 28% rate on collectibles (section 1). This is not a strategy but a fix. Tax a long-term gain on `GLD` in the US model at the collectibles rate. Then rerun the gold units, and compare a US holder's net verdicts. #2739 tracks the fix. Refuted if no verdict changes. data_through: 2026-12-10.
