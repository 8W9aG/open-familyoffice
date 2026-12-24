# Alpha Vantage: a Market-Data API

**Citation.** Alpha Vantage Inc. *Alpha Vantage API* [documentation](https://www.alphavantage.co/documentation/), [premium plans](https://www.alphavantage.co/premium/) and [terms of service](https://www.alphavantage.co/terms_of_service/), read 2026. It is a commercial data vendor, with no paper. The terms are governed by Massachusetts law.

**Status.** **Not applicable** for now. Don't subscribe. The terms grant personal use only, for activities "private and individual in nature". A public site that shows results from the data likely goes beyond that, so it would need a written agreement. The free key gives only the last 100 days of daily bars. The list of delisted stocks misses large delistings, so it doesn't fix the survivorship bias that Yahoo leaves (#231).

**Read.** Read on 2026-11-28 with `curl`, from the documentation page, the premium page and the terms PDF, as plain text. I read the sections on daily, adjusted and intraday prices, splits, dividends, earnings, listing status, historical options and economic indicators. I read one live reply: the documented example of `LISTING_STATUS`, the stocks delisted as of 2014-07-10, with the public `demo` key. The `demo` key refuses the other endpoints, and I didn't sign up for a free key. So I didn't see the fields that `SPLITS`, `DIVIDENDS`, `EARNINGS` or `HISTORICAL_OPTIONS` return.

## Summary

**Claim.** An API for "global equity" prices with "25+ years of historical data", plus corporate actions, listings, options, fundamentals, news and economic series. "The majority of our API endpoints can be accessed for free."

**What it offers, from the docs.**

- **Daily prices.** `TIME_SERIES_DAILY` returns "raw (as-traded)" bars. Its `outputsize=full`, the whole history, "is available to premium keys". Free keys get `compact`, "only the latest 100 data points". `TIME_SERIES_DAILY_ADJUSTED`, with adjusted closes and "historical split/dividend events", is premium.
- **Intraday prices.** Premium. Bars of 1 to 60 minutes, raw or adjusted, one month per call, back to January 2000.
- **Corporate actions.** `SPLITS` "returns historical split events". `DIVIDENDS` "returns historical and future (declared) dividend distributions".
- **Listings.** `LISTING_STATUS` returns "active or delisted US stocks and ETFs" on a date, for "any YYYY-MM-DD date later than 2010-01-01". The docs say it "is positioned to facilitate equity research on asset lifecycle and survivorship".
- **Options.** `HISTORICAL_OPTIONS` is premium. It "returns the full historical options chain for a specific symbol on a specific date". It accepts any date after 2008-01-01, and adds implied volatility and Greeks.
- **Fundamentals and earnings.** Statements "mapped to GAAP and IFRS taxonomies", "generally refreshed on the same day a company reports". `EARNINGS` adds estimates and surprises. Another endpoint gives estimates "along with analyst count and revision history".
- **Economic indicators.** These use the FRED API. Section 20 of the terms binds users to FRED's terms of use.

**Prices, from the premium page.**

| Plan | Requests | Price |
| --- | --- | --- |
| Free | 25 a day | none |
| Premium, the lowest | 75 a minute, no daily limit | USD 49.99 a month |
| Premium, the highest | 1,200 a minute | USD 249.99 a month |
| Annual | the same five rates | USD 499 to 2,499, labelled "2 months off" |

The premium page labels the annual prices "/month". Ten times the monthly price, with "2 months off", fits a price for the year.

**The terms.** Section 2(a) grants use "for personal, non-commercial use". Use is "commercial" if any of four criteria apply. Criterion i applies to any purpose beyond "investment analysis, research, testing, monitoring, and any other activities that are private and individual in nature". Criterion iii covers information from the platform used in "any type of commercial activity". It is one "that allows individuals or entities other than User to access information directly or indirectly". Criterion ii applies to use "on behalf of a corporation, firm, partnership, trust or any other association". The terms say nothing about storing data. Section 10 disclaims any warranty that the data are "free of defects, inaccuracies or errors".

## Where the claims go beyond the evidence

**The delisted list is far from complete.** The documented reply lists 431 stocks and ETFs delisted as of 2014-07-10, all on NASDAQ or NYSE. By year of delisting, it has 5 in 2008, 39 in 2009, 43 in 2010 and 145 in 2013. The five for 2008 include Merrill Lynch, but Lehman Brothers, Bear Stearns, Washington Mutual and Wachovia are absent. I searched by name as well as by symbol. So the list can't rebuild the universe "as it was", and the docs' claim of survivorship research goes beyond it. This is one reply from the `demo` key, so a paid key may return more.

**Listing dates are clipped.** In the same reply, AMR and H.J. Heinz show an IPO date of 2001-01-02, and Merrill Lynch shows 2006-12-28. All three listed decades before. Those dates look like starts of the vendor's data, not IPOs. So "25+ years" of history doesn't hold for these names.

**Nothing on revisions.** The docs don't say whether past prices, dividends or fundamentals are revised in place. They give no date when each value became known, except the declared dividends. The only "revision history" is for analysts' estimates. So collection is point-in-time only from the tick's own `seen_at` (`open_familyoffice/store/store.py`), as with Yahoo.

**FRED at one remove.** The economic series come from the FRED API. The docs don't say which vintage, so they are likely the latest, the problem that #295 fixed for FRED's own fetcher. Section 20 also binds the user to FRED's terms, so these series give nothing that `fetchers.fred` doesn't.

**Credit.** The docs state plainly which endpoints and history lengths are premium. They give raw prices as well as adjusted ones, which is the design that `open_familyoffice/data/markets/actions.py` needs (#272). The prices are public, with no hidden overage charges.

## Use in this repo

**The public site is likely commercial use.** The project shows its results to anyone on its site, which is not "private and individual" (criterion i). Criterion iii may apply too, since others reach the information "indirectly" through a tearsheet (#236). It is less clear, because it needs a "commercial activity", and the project charges nothing. So a personal key is not enough to publish, whatever the plan. The safe course is a written agreement with Alpha Vantage's sales team, which would decide what the site may show.

**Free use is too small.** Twenty-five requests a day, with 100 days of history for each, can't backfill a universe or feed the hourly tick. A first universe of 500 stocks, with bars, splits and dividends, needs about 1,500 requests a day. The USD 49.99 plan covers that in about 20 minutes. Cost is not the obstacle, the terms are.

**It doesn't fix survivorship.** #231 flags Yahoo as survivor-only (`registry/datasets/yahoo-finance.yaml`). This list is incomplete in the years that matter most for crises (`open_familyoffice/evaluation/stats/stress.py`, 2008), so `survivorship: free` wouldn't be honest for it. A source that is free of survivorship bias needs a complete record of delistings and their final returns.

**Options history is the one thing Yahoo lacks.** Daily chains since 2008, with implied volatility, would let hedges and options strategies be priced from quotes (#221, #175, #276). Before anyone pays for that, someone needs to answer three questions on a trial key. What is each row: a bid, an ask, a mid or a last trade? How complete are strikes and expiries in 2008 to 2010? How is the implied volatility computed? That trial needs the maintainer's account, so I didn't make it.

**No registry entry.** The recommendation is not to subscribe now. A dataset needs the maintainer's agreement (#6), and the terms need a contract first. If options pricing (#221) becomes a goal, this page's questions are the place to start.
