# Does a Company's Earnings News Move Its Suppliers, Customers and Competitors?

News about one company can matter to the companies that sell to it, buy from it or compete with it. If investors are slow to see the connection, the linked companies' prices should drift after the news, and a trader could follow it. We test this on the S&P 100 from 2009 to 2023, with links as they were known at each date. They are the customers that a company names in its annual report, the industry code on that report, and the past correlation of returns. The news is an earnings report that misses the analysts' consensus, or one that is unusual for the company. We hedge each linked company against the market and its sector, and hold it for 1, 3 or 5 sessions from the next open. None of the 18 trials passes at a 10% false discovery rate, and none is significant even alone. For the companies whose returns are most alike, the 95% interval after unusual news excludes a move with the news that would cover the cost of the trade, at every holding period. For suppliers the study is less precise. Their mean over 5 sessions is +17 basis points, but only 149 events give an interval from −15 to +49. We therefore detect no spillover trade between large linked companies, and the supplier link needs a wider set of companies.

**Status:** Published 2026-12-23. Changes since are in the addenda at the end.

## Introduction

A company's results carry information about other companies. When a retailer sells less than expected, its suppliers may soon sell less too, and its rivals may face the same weak demand. An efficient market moves all of them at once. If instead investors follow each company on its own, the news reaches the linked companies late, and their returns can be predicted.

Earlier work reports such delays over months. It leaves open whether they exist in the days after a dated event, in large and closely watched companies, and after costs. That is the question that a trader with a short horizon must answer. A short horizon also needs many events to be worth trading, and links between companies multiply the number of events that one piece of news can create.

This paper makes three contributions:

- It builds links between S&P 100 companies from 2,725 annual reports, each dated by the moment at which the report became public. No link is applied to the time before it was known.
- It tests four types of link with rules that were [posted before any return of a linked company was read](https://github.com/8W9aG/open-familyoffice/issues/3734#issuecomment-7977890269), and it counts every trial together with the 153 trials of two earlier studies on the same events.
- It separates a precise null result from an imprecise one, by giving the smallest effect that each trial could have found.

The question belongs to [which series help to predict which](../../docs/research-questions.md#8-which-series-help-to-predict-which).

## Related work

Cohen and Frazzini (2008) link suppliers to the customers that they name in their filings. They report that a strategy of buying suppliers whose customers had high returns, and selling those whose customers had low returns, earns over 150 basis points a month in abnormal return. They attribute this to investors who do not pay attention to the link. Menzly and Ozbas (2010) report that stocks in related supplier and customer industries predict each other's returns, and that the effect falls as analyst coverage and institutional ownership rise. Their second finding matters here, because the S&P 100 holds the companies with the most of both. If it extends to single companies, our sample is where a spillover should be smallest.

We differ from both in the signal and in the clock. Our signal is the surprise in an earnings report, not the source company's return, so that a general market or industry move does not count as news. Our clock is days from a dated release, not calendar months. The work on drift after a company's own earnings is the closest in design. Bernard and Thomas (1989) find that prices keep moving in the direction of the surprise for about 60 trading days. The project's [earlier study](../../docs/analyses/event-surprise.md) found such a drift in the S&P 100 after a miss, of −49 basis points over 3 sessions from 2009 to 2023. Its holdout from 2024 gave −44, with an interval from −119 to +32, which is too imprecise to settle it. We ask whether part of it passes to other companies.

The tests follow the literature on event studies, which MacKinlay (1997) surveys. Kolari and Pynnönen (2010) show that even a small correlation between companies that share an event date makes the usual tests reject far too often. This matters here, because one source event reaches several linked companies on one day.

Time is a further reason to expect less than the earlier work found. McLean and Pontiff (2016) report that predictors of stock returns earn 58% less after their publication. Our sample starts in 2009, after Cohen and Frazzini (2008) appeared.

## Method

**The source events.** A source event is an earnings release that a member of the S&P 100 filed with the US Securities and Exchange Commission (SEC) as Item 2.02 of a Form 8-K. Its surprise is the reported earnings per share less the analysts' consensus. It enters the study in two groups:

- **A miss** is a report below the consensus. This is the group after which the company itself drifted in the earlier study.
- **Unusual news** is a surprise more than one standard deviation from the mean of the company's last eight surprises. Each return after it is multiplied by the sign of the news, so that a positive mean is a move with the news.

**The links.** Each link uses only what was public when the source event was:

- **Supplier:** the linked company names the source as a customer, with a share of its sales, in its latest annual report (Form 10-K).
- **Customer:** the source's latest annual report names the linked company in this way.
- **Competitor:** the two companies have the same four-digit Standard Industrial Classification (SIC) code in the headers of their latest annual reports. The SEC's index gives only today's code. The codes of 11 companies changed over the sample.
- **Most alike:** the linked company is one of the five members whose hedged daily returns correlate most with the source's over the 252 sessions before the entry.

A script reads the 2,725 annual reports filed since October 2007, and finds each passage that names another member beside a percentage of sales. A reader then checked every pair that it found. The reader refused the pairs in which the second company was not shown to buy a share of the first's sales, such as a partner that shares a drug's profits. This was done before any return was read. It left 43 pairs (Figure 3).

**The linked company.** It must be in the S&P 100 when the news becomes public. It is left out if it had a filing of its own near the entry: any Form 8-K item but a list of exhibits, a late-filing notice, an activist's stake, or a share offering. The window runs from the open of the session before the entry to the close of the fifth session. This removes the largest confounder, because linked companies often report in the same week. It costs 48% of the competitors, 41% of the most alike, 33% of the customers and 30% of the suppliers after unusual news.

Several sources can reach one company before the same entry. They then count as one event, whose sign is that of the sum of their signs, and an event whose signs cancel is dropped. The shares above count the links before this step.

**The return.** The position opens at the first daily open after the news is public, and closes at the close of the first, third or fifth session. Let $r_{i}$ be the return of linked company $i$ over that time, $r_{m}$ that of the S&P 500 fund SPY, and $r_{s}$ that of the sector fund that fits the company best. The hedged return is

$$
h_{i} = r_{i} - \beta_{i} r_{m} - \gamma_{i} r_{s},
$$

where $\beta_{i}$ and $\gamma_{i}$ come from a regression on the 252 sessions before the entry. The mean of $h_{i}$ over the events is the effect.

**The tests.** The first test clusters the errors by entry day, which covers every company that one source event reaches, and allows for holding periods that overlap. The second scales each return by its past risk and adjusts for correlation within a day (Kolari & Pynnönen, 2010). The larger of the two p-values counts. A trial needs at least 100 events on 50 days. The procedure of Benjamini and Hochberg (1995) then controls the false discovery rate at 10% over this study's trials and the 153 earlier ones. Its proof is for independent tests, and these trials overlap, so the 10% is approximate.

**The costs.** A round trip pays the linked company's spread, 1 basis point of commission, and the spreads of the two hedges. This is 5.5 to 7.0 basis points on average. No borrowing fee is charged.

**The sample.** The study reads 2009 to 2023. The data from January 2024 to November 2026 form a holdout, to be read once and only for trials that pass. Prices come from Yahoo Finance and Alpha Vantage, the consensus from Alpha Vantage, and the filings from the SEC's EDGAR system.

## Do linked companies drift after the news?

We planned 24 trials: four links, two groups and three holding periods. Misses reach too few suppliers (94 events on 44 days) and customers (34 events on 28 days), so six trials could not be run. The other 18 are in Table 1 and Figure 1.

![Eighteen intervals of the mean hedged return, grouped by link. All of them cross zero. Those of suppliers and customers are wide, and those of the most alike companies are narrow.](media/trials.svg)

**Figure 1.** The mean hedged return of the linked company after another company's earnings news, 2009 to 2023, with its 95% interval. The numbers beside the rows are the sessions held. Values are positive in the expected direction, which is down after a miss. The animation adds the links one at a time.

**Table 1.** Every tested trial. The mean is the hedged return in basis points before costs, signed by the news for unusual news and unsigned for misses. The detectable effect is 2.8 clustered standard errors: the size that a single test at the 5% level finds 80% of the time. The interval and the detectable effect use the clustered test alone. The p-value is the larger of the two tests, so the full rule can need a larger effect.

| Link | News | Sessions | Events | Days | Mean | 95% interval | p | Adjusted p | Cost | Detectable |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Supplier | unusual | 1 | 149 | 81 | +4.3 | −10.5 to +19.2 | 0.56 | 0.99 | 6.1 | 21 |
| Supplier | unusual | 3 | 149 | 81 | +9.9 | −16.9 to +36.8 | 0.46 | 0.91 | 6.1 | 38 |
| Supplier | unusual | 5 | 149 | 81 | +17.1 | −15.0 to +49.3 | 0.29 | 0.80 | 6.1 | 45 |
| Customer | unusual | 1 | 109 | 96 | −5.1 | −26.6 to +16.3 | 0.64 | 0.99 | 5.5 | 30 |
| Customer | unusual | 3 | 109 | 96 | +7.5 | −36.7 to +51.7 | 0.74 | 0.99 | 5.5 | 62 |
| Customer | unusual | 5 | 109 | 96 | +7.7 | −43.1 to +58.6 | 0.76 | 0.99 | 5.5 | 72 |
| Competitor | unusual | 1 | 1,541 | 659 | −2.3 | −9.1 to +4.4 | 0.53 | 0.99 | 7.0 | 10 |
| Competitor | unusual | 3 | 1,541 | 659 | −3.2 | −14.1 to +7.7 | 0.56 | 0.99 | 7.0 | 16 |
| Competitor | unusual | 5 | 1,541 | 659 | −5.5 | −19.6 to +8.5 | 0.44 | 0.91 | 7.0 | 20 |
| Competitor | miss | 1 | 614 | 350 | +5.8 | −6.6 to +18.2 | 0.36 | 0.88 | 6.7 | 18 |
| Competitor | miss | 3 | 614 | 350 | +1.3 | −17.5 to +20.2 | 0.89 | 0.99 | 6.7 | 27 |
| Competitor | miss | 5 | 614 | 350 | +2.2 | −20.9 to +25.3 | 0.85 | 0.99 | 6.7 | 33 |
| Most alike | unusual | 1 | 5,496 | 1,035 | −1.0 | −3.9 to +1.9 | 0.83 | 0.99 | 6.5 | 4 |
| Most alike | unusual | 3 | 5,496 | 1,035 | −4.4 | −9.8 to +0.9 | 0.21 | 0.74 | 6.5 | 8 |
| Most alike | unusual | 5 | 5,495 | 1,035 | −1.9 | −9.5 to +5.7 | 0.66 | 0.99 | 6.5 | 11 |
| Most alike | miss | 1 | 2,585 | 638 | +3.9 | −0.6 to +8.4 | 0.13 | 0.71 | 6.5 | 6 |
| Most alike | miss | 3 | 2,585 | 638 | +1.3 | −7.6 to +10.2 | 0.77 | 0.99 | 6.5 | 13 |
| Most alike | miss | 5 | 2,585 | 638 | −2.2 | −13.2 to +8.7 | 0.94 | 0.99 | 6.5 | 16 |

No trial passes. The smallest p-value is 0.13, which 18 tests of nothing would be likely to produce, and it belongs to a move against the expected direction. Every interval includes zero. The holdout therefore stays unread, and remains available to a later study.

The null result does not have the same strength for each link. For the most alike companies after unusual news, the upper end of the interval is 1.9, 0.9 and 5.7 basis points at the three holding periods, against a cost of 6.5. This excludes, at the 95% level for each trial, a mean move with the news that pays for the trade. It does not hold for misses, where a fall of 7.6 or 13.2 basis points at three and five sessions remains possible. Nor does it hold for competitors, whose intervals at three and five sessions just pass the cost. For suppliers the interval at five sessions reaches 49 basis points, so an effect several times the cost remains possible. The mean of the supplier link rises with the holding period and has the expected sign, but a pattern of three overlapping estimates with p-values of 0.29 or more is not evidence.

The members with no link to the source give a control. After unusual news their mean is −0.6, −0.1 and −0.3 basis points at the three holding periods, over about 55,000 events. The measure itself is therefore not biased by an amount that matters here.

## Does the news reach linked companies at all?

A null result after the entry can arise in two ways. The linked price may move at once, which leaves no drift. Or the news may not matter for the linked company. The session that reacts to the news tells these apart. It runs from the close before the entry session to that session's close, so it starts before the position could open and cannot be traded.

![Two panels of five intervals: supplier, customer, competitor, most alike and no link. With the market and the sector fund hedged, all intervals cross zero. With the market hedged alone, the supplier's mean is about 20 basis points and its interval reaches just below zero.](media/reaction.svg)

**Figure 2.** The mean return of the linked company in the session that reacts to unusual news, signed by the news, with its 95% interval. Left: the market and the sector fund are hedged, as in the trials. Right: the market is hedged alone.

With the full hedge, no link shows a reaction (Figure 2, left). The means are +4.3 basis points for suppliers, −9.6 for customers, −3.0 for competitors and +0.8 for the most alike. For comparison, the company that reports moves by 155 basis points with its own unusual news in the [earlier study](../../docs/analyses/event-surprise.md). Little of the news specific to one large company therefore appears in the hedged price of another on that day.

One explanation is that the hedge itself removes the spillover, because the sector fund holds the source and its peers. We added a check of this after the trials had been read, and it is not a trial. With the market hedged alone (Figure 2, right), suppliers move +19.9 basis points with the news, with an interval from −0.1 to +39.9 and p = 0.051. Competitors move only +2.4 and the most alike +0.9. The sector hedge may thus hide part of a same-day reaction of suppliers, but it does not hide one of competitors or of the most alike. Among the ten rows of this check, one has a p-value below 0.05: customers after a miss, at −37.6 basis points on 34 events. One such row in ten is weak evidence.

## Which links exist among large companies?

![A bar for each of 43 pairs of a supplier and a customer, over the years 2008 to 2026. Nine of the bars, at the bottom, have Walmart as the customer.](media/customers.svg)

**Figure 3.** The pairs of a supplier and a customer that the annual reports name, from the first report that names the customer to the last. The labels are the companies' tickers. Allergan's link to Walgreens appears twice, because Walgreens had two tickers.

The width of the supplier intervals has a simple cause: large companies seldom name another large company as a customer. The reports of 165 companies over 19 years give only 43 pairs, and nine of them have Walmart as the customer (Figure 3). Others follow a few supply chains, such as chips to computer makers, engines to Boeing, and towers to telephone companies. The 149 supplier events after unusual news come from 83 releases and reach 18 suppliers. Walmart is the customer in 90 of the 149. The supplier result is therefore mostly a result about the companies that sell to Walmart.

## Discussion

The results fit a market that prices the links between its largest companies quickly, or in which one company's surprise says little about another. For competitors and the most alike the second reading has more support, because these companies barely move even on the day of the news. An earnings surprise may be mostly specific to the company. It may also carry two messages that cancel: weak demand hurts a rival, but a lost customer helps it. Our signed mean cannot separate these.

The results do not contradict the earlier work. Cohen and Frazzini (2008) measure a monthly effect on suppliers. Spread evenly over a month of 21 sessions, 150 basis points would be about 36 over five sessions, which lies inside our interval of −15 to +49. That comparison is ours and is only a scale, because their portfolios use all of a customer's return, and because the effect may have shrunk since its publication (McLean & Pontiff, 2016). We also expect most suppliers that depend on one customer to be smaller than the companies here, but we did not measure this. Menzly and Ozbas (2010) report that the effect weakens with analyst coverage, which would also predict a small effect in this sample.

For a trader the conclusion is narrow. Links do not turn one S&P 100 earnings report into several trades. These results do not support a plan to raise the number of independent short-horizon bets through competitors and look-alikes. The supplier link has the largest mean in the expected direction and the most support in earlier work, so [a follow-up](https://github.com/8W9aG/open-familyoffice/issues/3884) tests it alone on 1,000 companies once their data are ready.

## Limitations

- **The companies are large.** The result does not extend to small suppliers. Fewer analysts follow them, which may make a delay more likely, as Menzly and Ozbas (2010) report for industries.
- **The consensus may not predate the report.** The dataset does not show that its estimate is the one from before the release. A later revision would add noise or a bias to the sign of the news.
- **Some links are missing.** Many companies report a large customer without a name. A linked company with an unnamed customer counts as having no link.
- **The industry codes are coarse.** Two companies with one SIC code may not compete, and rivals can have different codes.
- **One exclusion looks ahead.** A linked company is left out for a filing after the entry, and an unscheduled filing cannot be foreseen. The study measures a clean effect, not a rule that could be traded as it stands.
- **The intervals are for single trials.** They are not adjusted for the number of trials, and the holding periods overlap.
- **Departed members have no surprises.** Twelve companies that left the index, and AES, have no surprises in the dataset, so they are never a source.

## Conclusion

A company's earnings news does not detectably move its suppliers, customers, competitors or closest look-alikes in the S&P 100 over the next one to five sessions. For the look-alikes, after unusual news, the data exclude a move with the news that would cover its costs. For the other links and for misses they do not. The intervals of suppliers and customers are the widest, because few large companies name one another as customers. A test of the supplier link on a wider set of companies is the natural next step.

## References

- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
- Bernard, V. L., & Thomas, J. K. (1989). *Post-earnings-announcement drift: Delayed price response or risk premium?* Journal of Accounting Research, 27, 1–36. [doi.org/10.2307/2491062](https://doi.org/10.2307/2491062).
- Cohen, L., & Frazzini, A. (2008). *Economic links and predictable returns*. Journal of Finance, 63(4), 1977–2011. [doi.org/10.1111/j.1540-6261.2008.01379.x](https://doi.org/10.1111/j.1540-6261.2008.01379.x).
- Kolari, J. W., & Pynnönen, S. (2010). *Event study testing with cross-sectional correlation of abnormal returns*. Review of Financial Studies, 23(11), 3996–4025. [doi.org/10.1093/rfs/hhq072](https://doi.org/10.1093/rfs/hhq072).
- MacKinlay, A. C. (1997). *Event studies in economics and finance*. Journal of Economic Literature, 35(1), 13–39. [jstor.org/stable/2729691](https://www.jstor.org/stable/2729691).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Menzly, L., & Ozbas, O. (2010). *Market segmentation and cross-predictability of returns*. Journal of Finance, 65(4), 1555–1580. [doi.org/10.1111/j.1540-6261.2010.01578.x](https://doi.org/10.1111/j.1540-6261.2010.01578.x).

## Appendices

### Appendix A: Reproduce

The prices, the consensus and the filings stay on the project's private Modal Volume, under `observations/` and `events/`. With access to it, stage `events/` and `observations/alpha-vantage-earnings`, and then run:

```bash
uv run python scripts/spillover_links.py            # or stage events/links/ from the Volume
uv run python scripts/event_spillover.py            # writes results.jsonl
uv run python scripts/event_spillover.py --table    # prints the trials
uv run python scripts/paper_figures.py
```

Nothing is random, so there is no seed. The rules of the hedge, the tests and the costs are those of the project's [first event study](../../docs/analyses/event-catalogue.md). A separate plain calculation of the supplier trial at three sessions gives the same 149 events and the same mean. It also gave the count of events by customer.

### Appendix B: Who did the work

The maintainer asked the question, and chose to sign the news by its surprise rather than by the source's price move. Claude Opus 5.6, as an agent of the project, wrote the rules and the code, read the pairs of suppliers and customers, ran the study, and wrote this paper and its figures. A subagent fetched the abstract of Menzly and Ozbas (2010). Neither that paper nor Cohen and Frazzini (2008) was read in full, because their publishers restrict them, so the claims cited here come from their abstracts.

## Addenda

### 2026-12-23

**We have now read more of Menzly and Ozbas (2010) than its abstract (#3883).** We read the article's Internet Appendix and the authors' draft of 2006, but not the published article itself. [The review](../../docs/literature/market-segmentation-cross-predictability.md) gives the details. No result of this paper changes. Two statements about their work become more exact:

- **Their coverage result is about single stocks.** The section *Related work* says that our sample is where a spillover should be smallest, if their finding extends to single companies. The section *Limitations* says that they report it for industries. In fact they rank single stocks by analyst coverage and by institutional ownership. The signal is the past month's return of the related industries. So the finding needs no extension to single companies, though it still concerns another signal than ours.
- **Their estimate for the most covered stocks is imprecise.** The coefficient falls from 0.287 in the fifth of stocks with the least coverage to −0.003 in the fifth with the most. The standard error of the last is 0.135. Their result therefore agrees with a small effect in the S&P 100, but it does not prove that there is none.

### 2026-12-24

**The comparison with Cohen and Frazzini (2008) used the wrong scale (#3884).** The section *Discussion* spreads their 150 basis points a month over five sessions, which gives about 36. Their figure is for a long and a short position together, whereas our mean is for one position. If each leg gave half, the comparable figure would be about 18 basis points. That also lies inside our interval of −15 to +49, so the conclusion does not change.

**The wider test of suppliers is done.** [Do Suppliers Follow Their Customers' Earnings News?](../supplier-spillovers-wide/README.md) tests 1,222 events after unusual news, for suppliers outside the S&P 100. None of its 6 trials passes, and its interval is only 13% narrower than the one here.
