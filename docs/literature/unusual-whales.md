# Unusual Whales

**Citation.** Unusual Whales, a vendor of options flow and market data. Site: [unusualwhales.com](https://unusualwhales.com/). API overview: [unusualwhales.com/public-api](https://unusualwhales.com/public-api). API documentation: [api.unusualwhales.com/docs](https://api.unusualwhales.com/docs). Pricing: [unusualwhales.com/pricing](https://unusualwhales.com/pricing). A commercial product, with no paper and no published method. Prices and pages change, so this page records them as read on 2026-11-28. **A mismatch:** the issue quotes "$250 per month" for the full market's historical option trades. Neither the pricing page nor the API page showed that price.

**Status.** **Planned.** The futures and options data (#221) need a source of option trades, and this is a candidate. It is a paid source, so #6 asks for the maintainer's decision first. No code in the repo uses it.

**Read.** Read on 2026-11-28 through a web-fetch subagent. It read in full the API overview and the pricing page. It read the first part of the documentation's index and of five endpoint pages in the source's own text. It read the rest of each only as a summary. Those pages cover option trades, flow alerts, multi-leg trades, congressional trades and insider transactions.

**Not read:**

- The terms page returned only its title.
- The pages on greek exposure (GEX), institutional holdings, dark-pool prints, rate limits and the Data Shop.
- The external page of rules for flow alerts.
- Pan and Poteshman (2006), whose abstract came back only as a summary.
- The studies of politicians' trades, which the subagent couldn't find at a checked address.

## Summary

**Claim.** An API with "100+ Endpoints Across 19 Categories", through "REST, WebSocket, Kafka, or MCP". It covers every US option trade with its side, the NBBO and Greeks, and flags of unusual activity. It also covers multi-leg strategies, greek exposure, and congressional, insider and institutional trades.

**Method.** A vendor's API. Its main parts, in the documentation's words:

- **Option trades.** The trades endpoint "only returns data for the latest trading day". History comes from a full-tape file per trading day. Each trade has its execution time (`executed_at`, UTC), price, premium and exchange. It also has the NBBO's bid and ask with their sizes and times, open interest, delta, gamma, implied volatility and OPRA trade codes. Side is set against the midpoint: "Ask side is defined as (ask + bid) / 2 < fill price", by the summary.
- **Flow alerts.** "Flow alerts are rule based aggregations on the full tape of option trades." Nine rules are named, such as `RepeatedHits` and `SweepsFollowedByFloor`. The documentation gives no thresholds for them, and points to an external page.
- **Multi-leg trades.** Strategies "reconstructed from their individual legs", with 37 labels. The method of matching legs isn't described.
- **Congressional trades.** Each record has a `transaction_date` and a `filed_at_date`. Its amount is "The reported amount range".
- **Insider trades.** Each record has a `filing_date` and a `transaction_date`. Form 144, a "notice of intended sale, not an executed trade", is mixed in with Forms 3, 4 and 5.

**Findings, as the source reports them.** Standard prices, not the sale shown on the page.

| Plan | Price per month, or per year billed annually | History | Requests |
| --- | --- | --- | --- |
| API Options Starter | $99, or $765 | 1 year | 25,000 a month |
| API Basic | $150, or $1,125 | 2 years | "Unlimited requests per day" |
| API Advanced | $375, or $2,835 | 2 years | the same |
| Startup | $750 (from the API docs) | 2 years | 160,000 a day, and commercial use |

The API overview states: "The Unusual Whales API is strictly for personal use. Redistribution is not allowed." The pricing page says that "Retail and API plans are for individual use", and points commercial use to the business plans.

## Where the claims go beyond the evidence

**"Unusual" is the vendor's rule, and it isn't published.** The flow alerts have names but no thresholds in the documentation. The `unusual` filter is a preset of conditions, such as volume above open interest and a premium of at least $10,000, that the vendor can change. A signal from these flags rests on rules the project can't see or date.

**Side is an inference.** A trade above the midpoint counts as bought at the ask. That rule misclassifies trades inside the spread, and the documentation reports no error rate. Multi-leg matching is also inferred, with no stated method.

**Only two years of history.** The API plans give at most two years. Two years can't test a strategy across a crisis, and a full tape of all US options is very large for one subscription.

**The terms are unread, and the API's summary is strict.** "Strictly for personal use" and "Redistribution is not allowed" are clear. No page read says whether a local store of the data is allowed. None says whether a public site may show results derived from it.

**Marketing evidence.** The site's testimonials are selected anecdotes, not tests (`forking-paths.md`). The one academic result the subagent reached is Pan and Poteshman (2006). It uses option volume that opens new positions, which a public tape doesn't separate. By its summary, stocks with low put–call ratios outperformed those with high ratios by more than 40 basis points the next day. That finding is unverified here.

**Credit.** The documentation gives both the trade date and the filing date for congressional and insider trades, and separates notices of intended sale. It states the NBBO behind each trade's side, which lets a user rebuild the side by another rule.

## Use in this repo

**Use the filing date, never the trade date.** Members of Congress may report a trade up to 45 days late. Insiders file Form 4 within two business days, and 13F holdings come out 45 days after the quarter. A backtest must act on `filed_at_date` or `filing_date`, which the API gives, as of the day after filing. It must also drop Form 144 notices, which aren't trades. This is the same point-in-time rule as FRED's release dates (#295).

**Rebuild any flag from the raw tape.** A "flow" signal should come from the trades themselves, with each threshold set in the project and counted as a trial (#7, #89). The vendor's alerts can't be dated or tested out of sample.

**Side and the NBBO for costs (#9).** The trade's NBBO at execution is what `CostModel.charge` needs for the spread of an options fill. That is the most useful field for the project, more than any signal.

**GEX is unread.** Standard greek exposure assumes that dealers are short what customers buy. The page on it wasn't read, so a GEX series from this API shouldn't be used until its assumption is checked.

**The paid sources compared.** Each one's terms, as the project's reviews found them:

| Source | What it would give | Terms that bear on the public site | Page |
| --- | --- | --- | --- |
| Unusual Whales | option trades with NBBO, 2 years | "strictly for personal use", no redistribution | this page |
| Alpha Vantage | full option chains by date, from 2008 | personal use only | `alpha-vantage.md` |
| Finnhub | market and alternative data | no sharing of "derived results" without approval | `finnhub.md` |
| Truflation | a daily inflation index | "for your internal use" | `truflation.md` |
| LunarCrush | social attention and sentiment | terms unread | `lunarcrush.md` |

For #221, Alpha Vantage's chains reach back to 2008, so they suit a backtest better than two years of trades. Both forbid redistribution, so either needs a written agreement before results reach the public site.

**A question for the maintainer.** The options:

1. Skip it. Options data for #221 come from Alpha Vantage or optionsDX, after the terms question is settled.
2. One month of API Basic, at $150, to read the terms and the GEX pages in full, and to sample the full tape.
3. Ask the vendor whether a research project may store the data and publish derived results.

The third option costs nothing, and the answer decides whether the other two are worth it.
