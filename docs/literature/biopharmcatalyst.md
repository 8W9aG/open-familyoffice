# BioPharmCatalyst, and Returns around Biotech Catalysts

**Citation.** BioPharmCatalyst, a site of [biotech catalyst calendars](https://www.biopharmcatalyst.com/calendars/fda-calendar), with market data that it credits to QuoteMedia. Read with the free primary sources, openFDA's [`drug/drugsfda`](https://open.fda.gov/apis/drug/drugsfda/) and the [ClinicalTrials.gov API](https://clinicaltrials.gov/data-api/api), and with three open studies:

- Mark J. M. Bohmann and Vinay Patel. "Informed options trading prior to FDA announcements". *Journal of Business Finance and Accounting* 49, 1211–1236, 2022. [DOI 10.1111/jbfa.12600](https://doi.org/10.1111/jbfa.12600), open access.
- Joseph Golec and John Vernon. "What's the 'Interest' in FDA Drug Advisory Committee Conflicts of Interest?" [NBER Working Paper 14932](https://www.nber.org/papers/w14932), 2009.
- Manish Singh, Roman Rocafort, Cai Cai, Kien Wei Siah and Andrew W. Lo. "The reaction of sponsor stock prices to clinical trial outcomes: An event study analysis". *PLoS ONE* 17(9), e0272851, 2022. [DOI 10.1371/journal.pone.0272851](https://doi.org/10.1371/journal.pone.0272851).

**Status.** **Not applicable** for now. I couldn't read BioPharmCatalyst's product, prices or terms, so it can't be recommended. The free sources can't give a point-in-time calendar of past events either. The studies find large moves on the day of an event, but no tested strategy that survives costs. Skip biotech events until the project starts recording a calendar of its own.

**Read.** Read on 2026-11-28.

- **BioPharmCatalyst.** The site is a Vue application. `curl` and the fetch tool got only a cookie notice, and `/pricing` and `/terms` returned 404. I didn't call its private API or use a browser. So I have read nothing about its features, history, prices or terms.
- **The primary sources.** I called openFDA's `drug/drugsfda` and the ClinicalTrials.gov API v2 (version 2.0.5).
- **The studies.** A subagent found and read them. Bohmann and Patel (2022) and Golec and Vernon (2009) came as PDFs, and I checked their key numbers against the extracted text. The subagent read Singh et al. (2022) through PubMed Central, and its Table 1 is an image on the journal's site, so I didn't check those values. Rothenstein et al. (2011, *JNCI*) is paywalled, and the subagent saw only its abstract, so I don't cite its numbers.

## Summary

**Claim.** BioPharmCatalyst tracks biotech catalysts: FDA decision dates, advisory committee meetings and trial readouts. That much comes from its page titles. The claims below come from the studies.

**What the free sources give.**

- **openFDA.** Approvals by application, each with its status and date. On 2026-11-28, its submission statuses counted 25,738 approvals ("AP"), 1,121 tentative approvals ("TA") and one complete response ("CR"). It holds no PDUFA goal dates. The data are public domain, under CC0.
- **ClinicalTrials.gov.** Each study's start, primary completion and completion dates, each marked `ESTIMATED` or `ACTUAL`, with the dates that each record was first and last posted. The API returns the current record only: a `history` path returned 404.

**Findings, as the sources report them.**

| Study | Sample | Finding |
| --- | --- | --- |
| Bohmann and Patel (2022) | 352 FDA "new drug approvals and related announcements" from 166 optioned firms, 1996–2016. Mean market cap about USD 18 billion. | Abnormal stock return on the day "approximately 1%". Implied volatility before the event "approximately 41%". Calls bought at the ask 5 days before and sold at the bid the day after return 17.25% on average. Out-of-the-money calls return 68.71% |
| Golec and Vernon (2009) | 24 of the 31 FDA advisory committee meetings of 2006 | For 12 product-specific events, cumulative abnormal returns of −2.48%, −11.15% and −5.91% over 3, 11 and 43 days. For general-topic meetings, "None of these CARs is statistically significant" |
| Singh et al. (2022) | 13,807 trial outcomes of 379 US firms, 2000–2020 | On the day, about −2% when endpoints are not met and +0.5% when they are met. Early biotech firms see "8.32%" higher abnormal returns than large pharmaceutical firms. Prices "stabilize" after the event |

## Where the claims go beyond the evidence

**The option return selects on the outcome.** Bohmann and Patel's sample is approvals and related announcements. Buying calls five days before an approval earns money, but a trader five days before didn't know the event would be an approval. Their 17.25% is an average over the events, with no strategy, no losing outcomes and no test. The firms are also large, not the small-cap biotech names the calendar is for.

**The free data have survivorship of outcomes.** openFDA records approvals almost alone, with one complete response among about 27,000 statuses. A backtest built from it sees only the events that went well, which is the bias #231 names for listings.

**No study tests decay or costs.** None of the three asks whether the effects shrank after they became known (`post-publication-decay.md`). Only Bohmann and Patel allow for a cost, the option spread. None allows for the gaps, halts and borrow costs of small-cap biotech (#9, #219).

**Small samples for the advisory committees.** Golec and Vernon's product-specific result rests on 12 events in one year. One meeting alone moved −96.30% over 11 days.

**Credit.** Singh et al. use a large sample, a five-factor model and bootstrap errors. Bohmann and Patel use the bid and ask for their option returns. Golec and Vernon report where their result isn't significant.

## Use in this repo

**Record the calendar first.** A backtest needs each event's date as it stood on each day, because PDUFA dates move and readouts slip. Neither free source keeps that. ClinicalTrials.gov marks a date `ESTIMATED` or `ACTUAL`, but its API gives only the current version. So the only point-in-time calendar is one that the project records itself, with `seen_at`, from the day it starts (`open_familyoffice/store/store.py`). The trial dates and the SEC 8-Ks that announce events (`registry/datasets/sec-edgar.yaml`) are the free sources to record.

**The event test is ready.** `docs/literature/event-studies.md` and `event-study-cross-correlation.md` give the tests for clustered event dates. The payoff is a few large jumps, so Sortino or CVaR describe it better than Sharpe (`open_familyoffice/evaluation/stats/metrics.py`).

**Options need quotes.** Implied volatility near 41% before the event, then its collapse, is the trade. A model can't price it, so an options strategy needs real chains (#221).

**Every rule is a trial.** A run-up rule, a sell-before-the-date rule, and each window and filter, enter the trial ledger (#7).

**BioPharmCatalyst stays unread.** Reading it needs a browser or the maintainer's account. If biotech events become a goal, read its terms first, as #279, #281 and #283 did for the other paid sources.
