# Do Suppliers Follow Their Customers' Earnings News?

A company that depends on one large customer should feel that customer's bad news. If investors are slow to connect the two, the supplier's price should drift after the customer reports, and a trader could follow it. An earlier study of the S&P 100 left this question open, because it found only 149 events. We test it again on suppliers outside the S&P 100, among the 1,000 US stocks with the largest traded value of each year from 2015 to 2023, delisted ones included. The links come from the customers that 7,927 annual reports name, each used only after it was public. We hedge each supplier against the market and its sector, and hold it for 1, 3 or 5 sessions from the next open. None of the 6 trials passes at a 10% false discovery rate. After unusual news, the mean over 5 sessions is +9 basis points, with a 95% interval from −19 to +37 and a cost of 16. The sample has 8 times the events of the earlier study, but the interval is only 13% narrower, because the returns of these suppliers spread twice as far. After a customer misses the analysts' consensus, the mean is −39 basis points over 5 sessions. It is not significant at the 5% level even alone (p = 0.06), and its adjusted p-value is 0.49. We therefore detect no trade in this link, and we cannot exclude one of a few tens of basis points.

**Status:** Published 2026-12-24. Changes since are in the addenda at the end.

## Introduction

A company that sells much of its output to one customer depends on that customer's fortunes. When the customer reports worse earnings than expected, the supplier may soon sell less. An efficient market moves both prices at once. If investors instead follow each company alone, the news reaches the supplier late, and its return can be predicted.

An [earlier study of the S&P 100](../event-spillovers-sp100/README.md) tested four kinds of link between companies and found no drift after earnings news. Its test of suppliers was weak, because large companies seldom name one another as customers. It had 149 events, 90 of them with Walmart as the customer. Its mean over five sessions was +17 basis points, with a 95% interval from −15 to +49. An effect several times the cost of the trade could therefore exist unseen. Earlier work also gives a reason to look beyond the largest companies, because related returns predict less where more analysts follow a stock (Menzly & Ozbas, 2010).

This paper makes three contributions:

- It builds links from 7,927 annual reports of 1,319 stocks outside the S&P 100, each dated by the moment at which the report became public. A reader judged all 897 pairs that a script proposed, before any return was read.
- It tests the supplier link alone, by the rules of the earlier study, which were [posted again with the few changes](https://github.com/8W9aG/open-familyoffice/issues/3884#issuecomment-8028940713) before any return was read. No supplier of the earlier study is in the sample, although many of the customers' releases are the same.
- It keeps delisted suppliers in the sample, by finding their registration numbers from their names. Most of them have no analysts' consensus, but a supplier needs none.

The question belongs to [which series help to predict which](../../docs/research-questions.md#8-which-series-help-to-predict-which).

## Related work

Cohen and Frazzini (2008) link suppliers to the customers that they name in their filings. They report that a strategy of buying suppliers whose customers had high returns, and selling those whose customers had low returns, earns over 150 basis points a month in abnormal return. They attribute this to investors who do not pay attention to the link. We use the same kind of link, but another signal and another clock. Our signal is the surprise in the customer's earnings report, not its return. Our clock is days from a dated release, not calendar months.

Menzly and Ozbas (2010) report that stocks in related supplier and customer industries predict each other's returns. In their Internet Appendix they rank single stocks by analyst coverage. The coefficient on related industries' past returns falls from 0.287 in the least covered fifth to −0.003 in the most covered, although the last has a standard error of 0.135. Our suppliers are smaller than the S&P 100 and probably have fewer analysts, so their result suggests a larger effect here than in the earlier study. We have no history of analyst coverage, so we do not test that directly.

Hou (2007) reports that large stocks lead small ones mostly within an industry, and that the lead comes from a slow response to bad news in particular. This bears on two parts of our design. The hedge removes the move of the sector, and a miss is bad news.

The customers' news follows the work on drift after earnings. Bernard and Thomas (1989) find that a company's own price keeps moving in the direction of its surprise for about 60 trading days. The project's study of [the same 1,000 stocks a year](../../docs/analyses/event-surprise-wide.md) found no drift after a company's own earnings miss. It found a small one after good news, which was not significant in its holdout. We ask about the supplier's price, not the company's own.

The tests follow the literature on event studies, which MacKinlay (1997) surveys. Kolari and Pynnönen (2010) show that even a small correlation between companies that share an event date makes the usual tests reject far too often. This matters here, because one release of Walmart reaches dozens of suppliers on one day. McLean and Pontiff (2016) report that predictors of stock returns earn 58% less after their publication, and our whole sample is later than the work of Cohen and Frazzini (2008).

## Method

**The suppliers.** Each year from 2015 to 2023 takes the 1,000 US stocks with the largest traded value in the year before, delisted ones included. Every company that was ever in the S&P 100 is then left out. A supplier is a stock of that year's list whose latest annual report (Form 10-K) names a customer in the study.

**The link.** The supplier's latest 10-K names the customer with a share of its sales. The report counts from the moment at which the US Securities and Exchange Commission (SEC) accepted it, until the next one, and for 550 days at most. A script finds each passage that names another company beside a percentage of sales, or soon after a phrase on customers of 10% or more. The search covers the S&P 100 companies and, among the other stocks, those that are listed today and have a consensus. It skips a company whose name, without words such as "Inc.", is a common word, such as Square or Snap. A reader then judged each pair once, and the verdict applies to every report that names the customer. The reader refused a pair when no passage gives a share of sales, when the second company is the seller or a rival, and when the name belongs to another company. For example, Time Warner Cable was not a part of Time Warner in these years. Of 897 pairs, 571 are customers.

**The delisted suppliers.** The SEC's list of tickers holds only companies that are listed today. For a stock that has since left the market, we match its name to the SEC's list of every name that a filer has had. We accept a match only if exactly one company of that name filed a 10-K in the years needed. This finds 373 of 442 delisted stocks.

**The customer's news.** The source event is an earnings release that a customer filed as Item 2.02 of a Form 8-K. The customer is in the S&P 100 or in the same year's 1,000 stocks. The surprise is the reported earnings per share less the analysts' consensus. A release enters in two groups:

- **Unusual news** is a surprise more than one standard deviation from the mean of the company's last eight surprises. Each return after it is multiplied by the sign of the news, so that a positive mean is a move with the news.
- **A miss** is a report below the consensus. The returns after it are not signed, so the expected direction is down.

**The exclusions.** A supplier is left out if it had a filing of its own near the entry: any Form 8-K item but a list of exhibits, a late-filing notice, an activist's stake, or a share offering. The window runs from the open of the session before the entry to the close of the fifth session. When several customers report before one entry, they count as one event with the sign of their sum, and signs that cancel leave no event.

**The return.** The position opens at the first daily open after the news is public, and closes at the close of the first, third or fifth session. Let $r_{i}$ be the return of supplier $i$ over that time, $r_{m}$ that of the S&P 500 fund SPY, and $r_{s}$ that of the sector fund that fits the supplier best. The hedged return is

$$
h_{i} = r_{i} - \beta_{i} r_{m} - \gamma_{i} r_{s},
$$

where $\beta_{i}$ and $\gamma_{i}$ come from a regression on up to 252 sessions before the entry, and at least 126. The mean of $h_{i}$ over the events is the effect.

**The tests.** The first test clusters the errors by entry day, which covers every supplier that one release reaches, and allows for holding periods that overlap. The second scales each return by its past risk and adjusts for correlation within a day. We adapt it from Kolari and Pynnönen (2010) to events on many days. The larger of the two p-values counts. A trial needs at least 100 events on 50 days. The procedure of Benjamini and Hochberg (1995) then controls the false discovery rate at 10%. It runs over this study's 6 trials and the 198 of the four earlier studies of the same kind of events. Its proof is for independent tests, and these trials overlap, so the 10% is approximate.

**The detectable effect** is 2.8 clustered standard errors. It is the size of effect that a single test at the 5% level finds 80% of the time.

**The costs.** These stocks have no measured spread in the project's data, so the spread is an assumption. A round trip pays 5, 10 or 20 basis points for a supplier ranked 1 to 333, 334 to 667 or 668 to 1,000 by traded value. It also pays 1 basis point of commission and the spreads of the two hedges. No borrowing fee is charged.

**The sample.** The study reads 2015 to 2023. The data from January 2024 to November 2026 form a holdout, to be read once and only for trials that pass. Prices and the consensus come from Alpha Vantage, the funds' and the S&P 100's prices from Yahoo Finance and Alpha Vantage, and the filings from the SEC's EDGAR system.

## Do suppliers drift after a customer's news?

All six planned trials have enough events to be run. Figure 1 sets them beside those of the earlier study, and Table 1 gives the numbers.

![Nine intervals of the mean hedged return of suppliers. For unusual news, each holding period has the interval of the S&P 100 study above that of this study, which is only a little narrower, and all six cross zero. For misses, the intervals at three and five sessions lie just above zero.](media/trials.svg)

**Figure 1.** The mean hedged return of a supplier after its customer's earnings news, with its 95% interval, in the study of the S&P 100 (2009 to 2023) and in this one (2015 to 2023). Values are positive in the expected direction, which is down after a miss. The numbers beside the rows are the sessions held. The earlier study had too few misses for a test. The animation shows the earlier study first, then this one.

**Table 1.** The six trials. The mean is the hedged return in basis points before costs, signed by the news for unusual news and unsigned for misses. The interval and the detectable effect use the clustered test alone. The p-value is the larger of the two tests, and the adjusted p-value counts all 204 trials.

| News | Sessions | Events | Days | Mean | 95% interval | p | Adjusted p | Cost | Detectable |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| unusual | 1 | 1,222 | 401 | +7.8 | −4.3 to +20.0 | 0.44 | 0.90 | 16.1 | 17 |
| unusual | 3 | 1,222 | 401 | +13.9 | −8.1 to +35.9 | 0.21 | 0.68 | 16.1 | 31 |
| unusual | 5 | 1,222 | 401 | +9.1 | −18.9 to +37.2 | 0.52 | 0.98 | 16.1 | 40 |
| miss | 1 | 657 | 232 | −8.3 | −24.6 to +7.9 | 0.79 | 0.99 | 16.4 | 23 |
| miss | 3 | 657 | 232 | −29.6 | −57.6 to −1.5 | 0.10 | 0.54 | 16.4 | 40 |
| miss | 5 | 657 | 232 | −39.2 | −72.3 to −6.0 | 0.06 | 0.49 | 16.4 | 47 |

No trial passes, so the holdout stays unread. The question that we set as the main one, unusual news held for five sessions, has a mean of +9.1 basis points. That is smaller than the +17.1 of the earlier study, smaller than its own cost, and well inside its margin of error. At every holding period, the mean after unusual news is below the cost of 16.1 basis points. The upper ends of the intervals are not, so a drift that pays for the trade remains possible.

Misses come closer to a result. The mean falls with the holding period, to −29.6 basis points at three sessions and −39.2 at five, and both intervals exclude zero. Three facts argue against a finding. First, these intervals use the clustered test alone, and the second test gives p-values of 0.10 and 0.06. Second, the three holding periods share most of their returns, so they are close to one piece of evidence. Third, the trials belong to a family of 204, in which p-values of this size are expected by chance. The adjusted p-values are 0.54 and 0.49. Our rules asked for 0.10, and we do not relax them after seeing the result.

A general fall of these stocks explains a small part of the misses. Over all days on which a supplier was in the universe, the same hedged return averages −2.7 basis points at three sessions and −4.4 at five. If we subtract these means, the interval at three sessions includes zero, and the one at five only just excludes it.

## Why are the intervals still wide?

This study was meant to be precise, and it is only slightly more so than the last one. It has 1,222 events after unusual news, against 149. If nothing else had changed, the standard error at five sessions would have fallen by a factor of 2.9. It fell by 13%, from 16.4 to 14.3 basis points.

**Table 2.** What sets the width of the interval at five sessions after unusual news. The spread is the standard deviation of the events' signed hedged returns. The simple standard error divides it by the square root of the number of events, and the clustered one also counts what events on nearby days share. The rows were added after the trials had been read, and are not trials.

| Study | Events | Spread | Simple standard error | Clustered standard error |
|---|---:|---:|---:|---:|
| S&P 100, 2009 to 2023 | 149 | 195 | 16.0 | 16.4 |
| 1,000 stocks, 2015 to 2023 | 1,222 | 421 | 12.1 | 14.3 |

Two causes undo most of the gain (Table 2). The larger one is the spread of the returns: a supplier's hedged return over five sessions spreads by 421 basis points, against 195 in the S&P 100. Smaller companies are the likely reason, but the two samples also cover different years. The other is that events cluster. The 1,222 events enter on 401 days, because one release reaches many suppliers, and suppliers of one customer move together. The mean correlation between two suppliers that enter on one day is 0.07 after the hedge.

This matters for any later test. A delay may be more likely where fewer analysts follow a company, but the noise of such companies is larger too. To halve the interval would take about four times the events, which is more than the news of 1,000 stocks over nine years can give. More suppliers of the same customers would add less than their number, because their events fall on the same days.

## Does the news reach suppliers on the day?

A null result after the entry can mean that the supplier's price moved at once, or that the news does not matter to it. The session that reacts to the news helps to separate these. It runs from the close before the entry session to that session's close, so it starts before the position could open and cannot be traded.

![Two panels, each with an interval for unusual news and one for misses. With the market and the sector fund hedged, both cross zero. With the market hedged alone, both lie above zero, near 20 basis points.](media/reaction.svg)

**Figure 2.** The mean return of the supplier in the session that reacts to its customer's news, positive in the expected direction, with its 95% interval. Left: the market and the sector fund are hedged, as in the trials. Right: the market is hedged alone.

With the market hedged alone, suppliers move +17.9 basis points with unusual news, with an interval from +3.5 to +32.4 and p = 0.015 (Figure 2, right). After a miss they fall by 21.8, from −41.8 to −1.7, with p = 0.033. The earlier study found +19.9 for unusual news with other suppliers, just short of significance. With the sector fund hedged too, the means shrink to +6.4 and −10.4, and neither is significant. These rows are checks that we planned, and their p-values are not adjusted.

Its row for misses, −9.7 with p = 0.49, has the same direction but is not significant.

The two studies together suggest that a customer's news may reach its suppliers on the day. The point estimates suggest that the supplier's sector shares most of that move, although we did not test the difference. The move is thus as consistent with news about an industry as with news about one customer's orders, and this design cannot tell the two apart.

## Which links does the study rest on?

![A bar for each of 15 customers, by the number of suppliers that name it. Walmart has 47, Amazon has 17, and the others have between 9 and 14.](media/customers.svg)

**Figure 3.** The customers with the most suppliers, among the 471 pairs whose customer has earnings news in the study. A pair counts once, however many annual reports name it.

The customers with news in the study number 124, in 471 pairs with 270 suppliers. Walmart alone has 47 of those suppliers, and 15 customers have 45% of the pairs (Figure 3). After the exclusions there are 1,258 entries after unusual news and 671 after misses. The first come from 562 distinct release times and reach 218 suppliers, and the second from 280 and reach 166.

The study is thus broader than the earlier one, but it still leans on Walmart. Its news is a part of 232 of the entries after unusual news, or 18%, against 60% before. For misses it is a part of 216, or 32%. These entries include 36 after unusual news and 14 after misses that have no hedged return, because the supplier had left the market or had too short a price history. The evidence on misses therefore owes much to a small number of days on which Walmart reported.

## Discussion

The results agree with those of the S&P 100. In both samples the mean after unusual news has the expected sign, and lies less than 1.3 standard errors from zero. The suppliers in the two samples do not overlap, so this is a second look and not a repeat of the first. Weighted by the inverse of their variances, the two means at five sessions combine to +12.6 basis points, with an interval from −8.5 to +33.7. That sum is ours and was not planned. It treats the two samples as independent, but they share many of the customers' releases, so the interval is probably too narrow. It still includes both zero and an effect twice the cost.

The results do not contradict Cohen and Frazzini (2008). Their 150 basis points a month belong to a long and a short position together, and our mean belongs to one position. If each leg gave half, spread evenly over a month of 21 sessions, it would give about 18 basis points over five sessions. That lies well inside our interval. The comparison is ours and only a scale, because their portfolios use all of a customer's return, and because the effect may have shrunk since its publication (McLean & Pontiff, 2016). A drift that builds slowly over a month would also be hard to see in five sessions.

Nor do we find the larger effect in less covered companies that the work of Menzly and Ozbas (2010) would lead us to expect. The mean after unusual news is smaller here than in the S&P 100. The two intervals overlap heavily, however, so the data do not show that the effect fails to grow. We also have no measure of coverage, and the 1,000 most traded stocks are not the least covered ones.

The misses, if they show anything, would fit the slow response to bad news that Hou (2007) reports. They deserve a clean test, but not one on the data that remain. The holdout has about three years, against nine here. At the same rate of events, its standard error at five sessions would be near 29 basis points, and it could detect a fall of about 80. A fall of 39 would most likely be missed. A useful test would need either several more years, or a signal with less noise than the return of one stock. For a trader the conclusion is that a customer's earnings report gives no supplier trade that we can show to pay for itself.

## Limitations

- **The consensus may not predate the report.** The dataset does not show that its estimate is the one from before the release. A later revision would add noise or a bias to the sign of the news.
- **One exclusion looks ahead.** A supplier is left out for a filing after the entry, and an unscheduled filing cannot be foreseen. The study measures a clean effect, not a rule that could be traded as it stands. The exclusion removes 36% of the links after unusual news, and 35% after misses.
- **Many links are missing.** In the reports that we read, many companies describe a large customer without a name. A supplier with an unnamed customer counts as having no link.
- **Some customers have no news here.** Foreign companies such as Shell file no Form 8-K, so their earnings are not events. Customers outside the S&P 100 that have since left the market were not searched for, because they mostly have no consensus in the dataset.
- **Some delisted suppliers are missing.** The script identifies 373 of 442 delisted stocks. The other 69 are not in the study.
- **One reader judged the pairs.** The reader was a language model, and no second reader checked its verdicts. They were recorded before any return was read. Because a verdict covers all reports of a pair, some reports may name the customer without a share of sales.
- **The spreads are assumed.** They follow the size of the company and not the day, so a spread that widens after news would cost more. No borrowing fee is charged for the short positions.
- **The intervals are for single trials.** They are not adjusted for the number of trials, and the holding periods overlap.

## Conclusion

Suppliers outside the S&P 100 do not detectably drift in the five sessions after a customer's earnings news. The wider sample gives 8 times the events of the earlier study, but its interval still runs from −19 to +37 basis points against a cost of 16. The mean after a customer's miss is −39 basis points, which is not significant by the rules of the study. Suppliers may move with the news on its day, but that move is not significant once the sector is hedged. The study therefore neither supports a trade nor excludes one.

## References

- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
- Bernard, V. L., & Thomas, J. K. (1989). *Post-earnings-announcement drift: Delayed price response or risk premium?* Journal of Accounting Research, 27, 1–36. [doi.org/10.2307/2491062](https://doi.org/10.2307/2491062).
- Cohen, L., & Frazzini, A. (2008). *Economic links and predictable returns*. Journal of Finance, 63(4), 1977–2011. [doi.org/10.1111/j.1540-6261.2008.01379.x](https://doi.org/10.1111/j.1540-6261.2008.01379.x).
- Hou, K. (2007). *Industry information diffusion and the lead-lag effect in stock returns*. Review of Financial Studies, 20(4), 1113–1138. [doi.org/10.1093/rfs/hhm003](https://doi.org/10.1093/rfs/hhm003).
- Kolari, J. W., & Pynnönen, S. (2010). *Event study testing with cross-sectional correlation of abnormal returns*. Review of Financial Studies, 23(11), 3996–4025. [doi.org/10.1093/rfs/hhq072](https://doi.org/10.1093/rfs/hhq072).
- MacKinlay, A. C. (1997). *Event studies in economics and finance*. Journal of Economic Literature, 35(1), 13–39. [jstor.org/stable/2729691](https://www.jstor.org/stable/2729691).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Menzly, L., & Ozbas, O. (2010). *Market segmentation and cross-predictability of returns*. Journal of Finance, 65(4), 1555–1580. [doi.org/10.1111/j.1540-6261.2010.01578.x](https://doi.org/10.1111/j.1540-6261.2010.01578.x).

## Appendices

### Appendix A: Reproduce

The prices, the consensus, the passages of the annual reports and the filings stay on the project's private Modal Volume. With access to it, stage them, and then run:

```bash
uv run python scripts/spillover_wide_links.py              # reads the annual reports
uv run python scripts/spillover_wide_links.py --filings    # the suppliers' own filings
uv run python scripts/event_spillover_wide.py              # writes results.jsonl
uv run python scripts/event_spillover_wide.py --table      # prints the trials
uv run python scripts/paper_figures.py
```

The file `results-pairs.jsonl` beside this paper holds the verdict on each of the 897 pairs. Nothing is random, so there is no seed. A separate plain calculation rebuilt the links, the exclusions, the hedges and the returns from the same sources of news. It gives the same 1,929 entries, and each trial's mean to within 0.5 basis points. The difference comes from one event of Roku in 2018, because the plain calculation asks for more past prices before it fits a hedge.

### Appendix B: Who did the work

The maintainer asked the question. Claude Opus 5.6, as an agent of the project, wrote the rules and the code, judged the pairs of suppliers and customers, ran the study, and wrote this paper and its figures. A fresh agent reviewed its citations and its numbers. The claims from Cohen and Frazzini (2008) and Hou (2007) come from their abstracts and from public summaries, because their publishers restrict the articles. Of Menzly and Ozbas (2010), the project has read the Internet Appendix and the authors' draft of 2006, but not the published article.
