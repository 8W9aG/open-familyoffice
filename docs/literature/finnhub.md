# Finnhub: a Market, Fundamental and Alternative-Data API

**Citation.** Finnhub. *Finnhub Stock API*: the [API documentation](https://finnhub.io/docs/api), its OpenAPI specification at `finnhub.io/static/swagger.json` (version "1.0.0", 117 paths), the [terms of service](https://finnhub.io/terms-of-service) and the [pricing page](https://finnhub.io/pricing), read 2026. The official Python client is [Finnhub-Stock-API/finnhub-python](https://github.com/Finnhub-Stock-API/finnhub-python), under Apache 2.0. It is a commercial data vendor, with no paper.

**Status.** **Not applicable.** The terms forbid sharing "derived results from the data" without written approval. That covers every tearsheet, metric and verdict that the public site would show. They also require that "all data must be deleted" when a subscription ends, which breaks a point-in-time archive. Most of the data that would help is premium, and the one free part that helps, filings as reported, is already free from SEC EDGAR.

**Read.** Read on 2026-11-28 with `curl`. I read the terms page in full, as plain text. I read the OpenAPI specification as JSON: each endpoint's description, its response fields and its `premium` note. The documentation page renders from that specification. The pricing page renders with JavaScript and gave 13 words of text, so I didn't see the plans or their prices. I read the Python client's `client.py` through the GitHub API. I didn't sign up or call the API.

## Summary

**Claim.** "Finnhub provides fundamental data, market data, estimates and alternative data for global stock markets."

**What it offers, from the specification.** Of the 117 paths, 29 carry no premium note. 79 say "Premium Access Required" or "Premium required.". The other 9 name a plan, say "Premium", or say "Access approved on a case by case basis".

| Endpoint | What it gives | Access |
| --- | --- | --- |
| `/stock/candle` | Daily bars "adjusted for Splits", intraday bars unadjusted, one month a call | premium |
| `/stock/split` | date, `fromFactor`, `toFactor` | premium |
| `/stock/dividend` | ex-date, amount, adjusted amount, pay, record and declaration dates, "going back 30 years" | premium |
| `/ca/symbol-change`, `/ca/isin-change` | symbol changes (US, EU, NSE, ASX) and ISIN changes (EU), 2,000 events a call | premium |
| `/index/constituents` | an index's current members | premium |
| `/index/historical-constituents` | index members through time | in the Python client, not in the specification |
| `/stock/financials-reported` | filings as reported, with `filedDate`, `acceptedDate` and the SEC access number | no premium note |
| `/stock/financials` | standardised statements "going back 30+ years" | premium |
| `/stock/earnings` | earnings surprises "going back to 2000" | no premium note |
| `/stock/supply-chain` | customers and suppliers, with price correlations over 2 weeks to 2 years | premium |
| `/stock/bbo` | historical NBBO, which "for US market" starts "from the beginning of 2026" | premium |
| `/economic` | economic series | the Fundamental or All in One plan |

**The terms, verbatim.**

- Users agree "to not redistribute or share access to data or derived results from the data obtained from Finnhub". The ban holds "without written approval from Finnhub".
- "All data must be deleted should your subscription to that data ends."
- "All plan listed on Finnhub website is strictly for personal use unless explicitly stated otherwise. Personal plan can’t be used by any business even internally without a written approval."
- A personal subscriber's signature is used on an exchange subscriber agreement "to certify that you are Non-Professional individual subscriber".
- "There is a 30 API calls/second limit on top of all plan's limit."
- "We may change the Terms from time to time without notice."

## Where the claims go beyond the evidence

**Historical constituents aren't documented.** The issue's main hope was `indices_hist_const`, the standard fix for survivorship (#231). The Python client calls `/index/historical-constituents`, but the specification has no such path. So its depth, its index list and its access are unknown. The current members (`/index/constituents`) are premium, and they don't fix survivorship.

**The supply chain has no dates.** Each record gives a related company, whether it is a customer or a supplier, and six price correlations. It has no source, no date when the link began or ended, and no date when Finnhub learned of it. So a backtest can't tell which links were known at the time. Its "relationships" can't serve as point-in-time edges for the dependency graph (#187).

**Corporate actions are complete on paper only.** The dividend record has every date that #272 and #274 need, including the declaration date. But it is premium, and the terms forbid keeping it after a subscription ends.

**Nothing on revisions.** The specification doesn't say whether candles, statements or estimates are revised in place. Only `financials-reported` carries the time each figure became public: the SEC's acceptance time.

**Credit.** The specification is public and machine-readable, and it marks each endpoint's access. The as-reported filings carry their acceptance times, which is what point-in-time fundamentals need.

## Use in this repo

**The terms rule it out.** The site publishes results from its data to anyone (#236). The terms forbid sharing "derived results" without written approval. The deletion clause also conflicts with `open_familyoffice/store/store.py`'s archive. That archive keeps every value with its `seen_at` time, for good, so that a past backtest can be run again. A written agreement would have to cover both points before any use.

**The free part is already free.** `/stock/financials-reported` repackages SEC filings, and the specification points to a Kaggle copy of the SEC's data. The project already reads EDGAR directly, under the SEC's own terms (`registry/datasets/sec-edgar.yaml`).

**The five sources' terms, side by side.**

| Source | What it allows | Derived results on a public site | Data kept after use ends |
| --- | --- | --- | --- |
| Finnhub (this page) | personal use only | forbidden without written approval | must be deleted |
| Alpha Vantage (`alpha-vantage.md`, #279) | personal use, "private and individual in nature" | likely outside the licence | not stated |
| LunarCrush (`lunarcrush.md`, #278) | the pricing FAQ allows commercial use "within the limits of your selected plan" | the terms returned only a title, so unread | unread |
| Yahoo, through yfinance | yfinance says the API "is intended for personal use only" | not checked: #340 | not checked: #340 |
| FRED (`fred-api-point-in-time.md`, #296) | allowed, with FRED's notice and a link | allowed, except series marked "Copyright" | no limit stated in what I read |

**Yahoo is the open question.** The site's prices come from Yahoo today. yfinance's own README warns that Yahoo's API is for personal use, and points to Yahoo's terms. I opened #340 for the maintainer to read those terms and decide what the site may show.

**No registry entry.** Finnhub fails on terms before cost, so I didn't price a plan. A dataset needs the maintainer's agreement in any case (#6).
