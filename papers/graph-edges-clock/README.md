# When the Clock Predicts the Market: Closing Hours in a Daily Dependency Graph

A daily dependency graph joins two series when the change of one predicts the next day's change of the other. Two daily series of one date can close at different hours, and the news between the two closes then falls on day 0 for one series and on day 1 for the other. We measure how much of a graph of 291 market and macroeconomic series comes from this overlap. From hourly bars, the daily closes of 22 futures are taken between 12:00 and 16:00 New York time, those of US stocks at 16:00, and those of currencies at about 19:00. In the graph's build as of 1 January 2020, the source closes later than the target in 23% of the daily pairs with known hours. Those pairs hold 46% of the pairs that keep a usable Granger edge. When the source is moved one more day back, 5% of these edges keep their sign and stay significant on the build's own dates, against 19% of the edges with no overlap. The usual safeguard does not find the problem. After the build, from 2020 to 2026, the overlapping edges replicate 63% of the time, and 6% of the time with the extra day. Between stocks and futures, edges from the series that closes later replicate 32% of the time, and none of the 73 edges in the opposite direction does. The overlap is present in every period, so its edges often replicate. The graph now marks them as not usable.

**Status:** Published 2026-12-24. Changes since are in the addenda at the end.

## Introduction

A graph of which series help to predict which is a natural source of trading ideas. It is also a large search, so its links need more than a small p-value. The usual safeguards are a correction for multiple testing, a check that a link's sign holds in separate periods, and a test on data after the search. Each of them guards against chance. None of them guards against a fault in the data that is the same on every day.

The hour of a daily close is such a fault. A US stock closes at 16:00 in New York. The daily close of a copper future is taken at about 13:00. News that arrives at 14:30 on Monday moves the stock's change of Monday and the future's change of Tuesday. A daily regression then finds that the stock predicts the future. Nobody can trade the link, because the future had already moved when the stock's close was known.

The question came from one failed strategy of this project. The graph held an edge from the shares of Freeport-McMoRan, a copper miner, to copper futures, at a lag of one day. A strategy that followed the miner on hourly bars [lost money before costs](https://open-familyoffice.com/strategies/copper-follows-freeport-session-hourly.html). Measured from 16:00 to 16:00, the lead was gone. The strategy's report asked whether other edges have the same cause. Our contributions are:

- A measurement of the hour at which the daily close of each future, currency, coin and index of the graph is taken, from hourly bars.
- A count of the graph's daily edges whose source closes later than its target.
- A test of those edges with the overlap removed, on the build's own dates and on the seven years after it.
- A rule for the graph, which marks each such edge.

The work bears on question 8 of the project's [research questions](../../docs/research-questions.md), which asks which series help to predict which.

## Related work

Lo and MacKinlay (1990) show that a contrarian strategy can profit when some stocks lead others, with no overreaction in any of them. They consider whether prices recorded at different times cause the lead in their weekly data, and conclude from their earlier work that this cannot explain all of it. Real leads exist as well: Hou (2007) reports that news spreads slowly from large to small firms of one industry. Our case is simpler and more regular than the stock that trades rarely, whose last price is old. Each series here trades actively, and its daily value is struck at a fixed hour. The gap between two such hours is the same every day, so it acts on every observation.

The graph's tests come from standard work. Its Granger test uses standard errors that allow for heteroskedasticity and autocorrelation (Newey & West, 1987). Its q-values are meant to control the false discovery rate over the search (Benjamini & Hochberg, 1995). That method's proof assumes independent tests, and the graph's tests share series and dates. Its second method, PCMCI, tests each link given the past of the other series (Runge et al., 2019). These methods treat the observations of one date as made at one time. An error in that premise is not an error of the test, and a better test does not remove it.

Two earlier papers of this project are close to this one. The [first graph](../dependency-graph/README.md) found that dating a macroeconomic value by its release, and not by the day it describes, made false links with q-values as small as $10^{-99}$. It also proposed that a noon exchange rate makes the stock market appear to lead the dollar, and named the hour of sampling as a limitation. The [study of edges after their build](../graph-edges-out-of-time/README.md) found that usable Granger edges replicate far more often than a control. It also found that the replication is concentrated in links from market prices to macroeconomic series. It repeated the explanation, and inferred that such a lag would not decay. Neither paper tested it. This paper measures it.

## Method

**The build.** The graph reads daily prices from Yahoo Finance and economic series from FRED, the database of the Federal Reserve Bank of St. Louis. The build as of 1 January 2020 uses only values known on that date. We use its daily edges: 328,960 Granger tests over ordered pairs at lags of 1 to 5 days. The test at lag $L$ regresses the target's change on its own last $L$ changes and on the source's last $L$ changes, and tests the source's coefficients together. The fit reads the first 80% of the dates that the two series share. An edge is a *discovery* when its q-value is at most 0.10. We call an edge *usable as built* when it is a discovery, its sign is the same in three separate periods of the fit, and its sign holds in the last 20% of the dates. We also count the 243,100 daily PCMCI links of a build as of the same date.

**The hour of a close.** For each Yahoo series with hourly bars, we take the hourly close at each New York hour, one a day, and its returns from one day to the next. The hour of the daily close is the hour whose returns have the highest rank correlation with the daily returns. Ranks limit the weight of the days on which a futures series changes contract. The two series can make that change on different days. When the next hour is within 0.01 in rank correlation, the close lies between the two, and we take the midpoint. For a future we read only the hours of the day session, because a match at night, when few contracts trade, is an accident of the hourly series. This changes the answer only for corn. The bars run from 2024 to 2026.

One correction comes from outside the bars. The two stock index futures settled 15 minutes after the stocks until 26 October 2020, when [CME moved the time](https://cmegroup.com/education/articles-and-reports/faq-daily-settlement-price-determination-time-change.html) to the stocks' close. The daily data agree. We take the part of the Nasdaq-100 future's daily return that the fund `QQQ` does not share, and correlate it with the fund's next overnight return. The t-statistic is 4.6, 5.4 and 2.3 in three periods before the change, and −1.3 and −0.8 in two periods after it. Most of each fit is before 2020, so we use 16:15 for both futures.

For FRED's series, the hour comes from the publisher. The Treasury's yield curves use quotes taken ["at or near 3:30 PM"](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/treasury-yield-curve-methodology). The exchange rates of the H.10 release are [noon buying rates in New York](https://www.federalreserve.gov/releases/h10/about.htm). Cboe calculates the VIX index [until 4:15 p.m.](https://cdn.cboe.com/api/global/us_indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf) Nine daily series have no published hour that we could find. They include the high-yield credit spread, the oil spot price, the broad dollar index and the inflation-protected yields. Their pairs form a group of their own, *unknown*, and we do not guess.

**The overlap.** Let $h_s$ and $h_t$ be the hours at which the source and the target close. The source's change on day $d-1$ covers the time up to $h_s$ of that day. The target's change on day $d$ starts at $h_t$ of day $d-1$. When

$$
h_s > h_t ,
$$

the two changes share $h_s - h_t$ hours, and the pair *overlaps*. The pair is *clean* when the source closes no later than the target. A currency needs one more rule. Since August 2010, the source of our currency data has no bar dated Friday, so on a Friday the graph reads the close of Thursday evening. A currency therefore closes later than a stock from Monday to Thursday, and earlier on Friday. The pair overlaps in both directions.

A Granger test at lag $L$ contains lag 1, so the overlap reaches every lag. PCMCI tests one lag at a time, so only its lag 1 is affected.

**The extra day.** The test of the overlap is to remove it. We refit an edge with the source moved one more day back, so that its latest change ends before the target's change starts. An edge that only the overlap makes then disappears. A real lead of one day disappears too, so the result must be read against the clean edges, which lose the same day of information. We refit one edge for each ordered pair that has an edge usable as built, the one with the smallest p-value. The control is a random sample of 2,000 clean edges that were not discoveries. Each refit is made on the build's own fit dates, and again on the dates after the build, from 1 January 2020 to 10 December 2026. An edge is *kept* when the refit has the build's sign and $p < 0.05$.

## When is each daily close taken?

![Copper's daily close is taken at 13:00 New York time, a stock's at 16:00, and a currency's at about 19:00](media/hours.svg)

**Figure 1.** Each series with hourly bars, at the New York hour whose hour-to-hour returns agree best with its daily returns. A close that falls between two hours is drawn at the better of the two.

The closes of one date are spread over eight hours (Figure 1). The metals close first among the large contracts: copper and platinum at 13:00, and gold and silver between 13:00 and 14:00. Crude oil and natural gas close between 14:00 and 15:00, Treasury futures at 15:00, and, since October 2020, stock index futures at 16:00 with the stocks. The measurement is sharp for most series. For copper, the rank correlation is 0.992 at 13:00 and 0.954 at 14:00. For eleven US funds, it is at least 0.995 at 16:00. It is weaker for the farm contracts, at 0.71 to 0.91, whose daily and hourly series often follow different contracts. Their hours are therefore less certain.

Currencies close at 19:00 or 20:00 in New York, about midnight in London, and coins at 00:00 UTC. The graph's rule takes 20:00 for both. The choice changes no pair, because no other series closes after 16:15. So the daily bar of a currency holds three hours of news or more that the stock's bar of the same date does not.

## How many edges can the clock make?

**Table 1.** The daily edges of the build as of 1 January 2020, by whether the source closes later than the target. The last column counts ordered pairs with at least one edge usable as built.

| Method | Group | Edges tested | Discoveries | Usable as built | Pairs |
|---|---|---|---|---|---|
| Granger | Overlapping | 72,050 | 11,020 | 6,179 | 2,090 |
| Granger | Clean | 239,200 | 14,247 | 5,278 | 2,409 |
| Granger | Unknown hour | 17,710 | 3,062 | 1,490 | 568 |
| PCMCI | Overlapping, lag 1 | 10,403 | 60 | 50 | 50 |
| PCMCI | Overlapping, lags 2 to 5 | 41,612 | 28 | 13 | 13 |
| PCMCI | Clean | 175,895 | 392 | 188 | 187 |
| PCMCI | Unknown hour | 15,190 | 63 | 35 | 34 |

The overlapping edges are far more likely to pass the graph's checks (Table 1). Of the Granger edges with an overlap, 8.6% are usable as built, against 2.2% of the clean ones. They are 23% of the edges with known hours and 54% of the usable ones. The effect is strongest at lag 1, where 1,679 overlapping edges are usable, and weaker at each longer lag, down to 894 at lag 5. That is the pattern expected when the first lag carries the effect and the others dilute it.

The direction of the edges shows the same thing. The graph tests each pair of a stock and a future both ways. A usable edge runs from the stock to the future in 519 of the 3,900 pairs in which the stock closes later, or 13%. In the opposite direction, it does so in 73 of the same 3,900 pairs, or 2%. A lead in economic time has no reason to follow the order of the closing hours so closely.

PCMCI is affected less. Its 50 overlapping links at lag 1 are 17% of its 286 usable daily links.

## Does an edge survive the removal of the overlap?

![Edges whose source closes later replicate 63% of the time after the build, and 6% with the source one more day back. The others replicate 9% of the time](media/refits.svg)

**Figure 2.** The share of Granger edges that keep the build's sign with $p < 0.05$. The solid bars, which appear first, are the refit as built. The pale bars have the source moved one more day back. The groups have 2,090, 2,409 and 2,000 edges.

On the build's own dates, almost no overlapping edge survives the extra day (Figure 2, left). As built, the refit keeps 2,089 of the 2,090 edges, as it should, because the data are the same. With the source one more day back, it keeps 96, or 4.6%. The control keeps 3.6% under the same change. At the extra day, the overlapping edges therefore carry little more information than edges that were never discovered. The clean edges lose most of their number too, but 19.4% of them remain. An extra day costs a clean edge some real or sampled information. It costs an overlapping edge nearly everything.

The edges with the strongest evidence are the most affected. Of the 855 overlapping edges with $q \le 0.001$, 2.2% survive the extra day. Of the 419 clean edges with $q \le 0.001$, 30.5% do.

## Does a test after the build find the problem?

The natural defence is to test an edge on data that the search did not see. For this fault, the defence fails, and it prefers the wrong edges (Figure 2, right). After the build, 62.6% of the overlapping edges replicate. With the extra day, the same edges fall to 6.4%. The clean edges then keep 6.7% and the control 4.2%. Without the extra day, the clean edges replicate 8.9% of the time and the control 7.2%. The control is above the 2.5% that chance alone would give for one sign at this level, so the test itself rejects too often. A rate has a meaning only beside the control's.

The two groups also differ in kind. More than half of the overlapping edges have a FRED series or an index as the target, and most clean edges join two stocks. Onto a FRED series or an index, 79.2% of the 1,150 overlapping edges replicate. Onto a traded price, 42.2% of 940 do, against 8.9% of the 2,389 clean edges. The closest comparison holds the kinds fixed and turns the direction. From a stock to a future, where the stock closes later, 32.0% of 519 edges replicate. From a future to a stock, with no overlap, none of 73 does.

The reason is simple. An overlap is a property of how the data are recorded. It was there before 2020 and it is there after 2020, so the link often replicates, most of all onto currencies and FRED series. A link that is stable over decades, has a tiny p-value and replicates out of sample is what a researcher hopes to find. Here it is mostly a sign of an artefact.

**Table 2.** The overlapping pairs with the most edges, by the kinds of their source and target. The columns give the rounded share kept on the build's own dates with the extra day, and after the build with and without it.

| Source | Target | Pairs | Own dates, extra day | After the build | After, extra day |
|---|---|---|---|---|---|
| Stock | FRED series | 918 | 2% | 81% | 7% |
| Stock | Future | 519 | 4% | 32% | 11% |
| Stock | Currency | 167 | 5% | 79% | 1% |
| Currency | FRED series | 78 | 0% | 92% | 0% |
| Future | FRED series | 62 | 8% | 55% | 0% |
| Currency | Future | 49 | 2% | 37% | 0% |
| Currency | Stock | 45 | 13% | 7% | 4% |
| Stock | Index | 34 | 6% | 76% | 0% |
| Future | Stock | 32 | 19% | 22% | 6% |

The largest group runs from stocks to FRED series (Table 2). Its targets are the exchange rates struck at noon and the yields struck at 15:30, both before the stocks close. These edges replicate 81% of the time. The earlier study reported that links from market prices to FRED series replicate 73% of the time, and those onto market prices much less. Its rates count each lag as an edge, over all frequencies and a slightly smaller set of series, so the two do not compare exactly. Table 2 still suggests that much of that contrast is the clock.

The q-value misleads in the same way. The earlier study found that a smaller q-value predicts replication, and the project's draw of new strategy ideas suggests only edges with $q \le 0.001$. Within that cut, 81.2% of the overlapping edges replicate, and 11.2% of the clean ones, against 7.2% of the control. For a clean daily edge, a q-value under 0.001 therefore adds only a little.

The pairs with an unknown hour fall between the two groups. They replicate 53.7% of the time, and 18.5% with the extra day. The high first number suggests that many of them overlap as well. The second is the highest of any group. A credit spread computed from bond prices that adjust slowly could behave in this way, but this paper does not test that.

## Discussion

The results give one consistent picture. The daily graph finds two kinds of edge. The first follows the order of the closing hours, vanishes when the overlap is removed, and replicates in every period. The second does not follow the clock, and after the build it holds only slightly more often than the control. We find little in the graph's daily edges that a trader could use.

This changes how the earlier results should be read. The replication of usable edges after the build was the main evidence that the graph's selection carries information. For daily Granger edges with known hours, that evidence comes almost entirely from pairs that overlap. The monthly, weekly and quarterly edges are a separate matter. A few hours are a small part of a month, and this paper does not test them.

**What the graph does now.** The graph marks an edge when its source closes later than its target. The edge is still tested, stored and counted in the correction for multiple testing, so the size of the search stays honest. It is no longer usable, so the draw of strategy ideas does not suggest it. The report on a strategy that rests on it says why. Of the 174 daily edges that the draw could suggest, 37 overlapped, and they are gone. The rule keeps the best three sources of each target, so two more daily edges came in.

We considered two other rules. Dropping the pairs before the test would hide how many there are, and would change the q-value of every other edge. Moving the source one more day back for these pairs would keep a clean test. PCMCI tests all series at once, though, and one series can be the source of one pair and the target of another, so it cannot use that rule. The refits show that marking loses little: 4.6% of the overlapping edges survive the extra day, and the control's 3.6% suggests that most of those are chance.

**Beyond this graph.** Any study that joins daily closes from different markets has the same exposure. The check is cheap. Compare the closing hours, and refit each lead with one more day of lag.

## Limitations

- **The hours are measured from 2024 to 2026.** The build's data start decades earlier. A market can move the time of its close, and a pair's group would then be wrong for part of the fit. The stock index futures were such a case, and we found it only by looking outside the hourly bars. Other changes may remain, and they could leave an overlapping pair among the clean ones.
- **The extra day also removes real leads of one day.** The test cannot tell an overlap from a true lead that lasts less than a day. The clean edges, the direction of the edges and the hourly test of the copper strategy support the reading here. An hourly test of each pair would settle it, but hourly history is short.
- **An hour is a coarse measure.** Closes a few minutes apart count as equal when their measured hours are equal. A pair whose measured hours differ by half an hour is marked, although it shares little news.
- **The currency rule is broad.** It marks each pair of a currency and another kind of series in at least one direction, and most pairs in both.
- **Dependent edges.** The edges share series, dates and shocks, so the counts overstate the number of separate findings, and we give no intervals.
- **The unknown hours stay usable.** The graph does not mark an edge when it does not know an hour. Their replication rate suggests that many of these 568 pairs deserve the mark.
- **One build.** The counts come from the build as of 1 January 2020. The PCMCI links come from a build made on raw changes. The project's later builds use normal scores.
- **Data that changed.** The project removes false prices from its data over time. On the data read for the refits, 20 of the 2,409 clean edges do not repeat the build's result, of which 16 run from a future to a stock.

## Conclusion

About half of the usable daily Granger edges in this graph join series whose closing hours overlap. Of the pairs whose hours are known, those whose source closes later than its target are 23% of the pairs tested and 46% of the pairs with a usable edge. Few of their edges survive when the source moves one more day back. As built, they replicate 63% of the time after the build, because the clock does not change. A replication test on later data is therefore no defence against a fault in how the data are timed. The graph now marks these edges, and the daily edges that remain show little evidence of a lead that lasts.

## References

- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
- Hou, K. (2007). *Industry information diffusion and the lead-lag effect in stock returns*. The Review of Financial Studies, 20(4), 1113–1138. [doi.org/10.1093/rfs/hhm003](https://doi.org/10.1093/rfs/hhm003).
- Lo, A. W., & MacKinlay, A. C. (1990). *When are contrarian profits due to stock market overreaction?* The Review of Financial Studies, 3(2), 175–205. [doi.org/10.1093/rfs/3.2.175](https://doi.org/10.1093/rfs/3.2.175).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Runge, J., Nowack, P., Kretschmer, M., Flaxman, S., & Sejdinovic, D. (2019). *Detecting and quantifying causal associations in large nonlinear time series datasets*. Science Advances, 5(11), eaau4996. [doi.org/10.1126/sciadv.aau4996](https://doi.org/10.1126/sciadv.aau4996).

## Appendices

### Appendix A: Reproduce

The series are private: they stay on the project's Modal Volume, and only hours, counts and rates are published. Stage the two datasets that the graph reads, and the build as of 2020 that the Volume keeps under its own name. Then measure the hours and run the study:

```bash
STAGE=$(mktemp -d /tmp/ofo-graph-XXXXXX); mkdir -p "$STAGE/observations" "$STAGE/graphs"
modal volume get open-familyoffice-data observations/yahoo-finance "$STAGE/observations/"
modal volume get open-familyoffice-data observations/fred "$STAGE/observations/"
modal volume get open-familyoffice-data graphs/all-2020-01-01.jsonl "$STAGE/graphs/"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
uv run python scripts/graph_clock_measure.py "$STAGE/observations/yahoo-finance" --out "$STAGE/closes.jsonl"
uv run python scripts/graph_clock.py --build "$STAGE/graphs/all-2020-01-01.jsonl" \
  --pcmci "$STAGE/pcmci.jsonl" --store "$STAGE" --closes "$STAGE/closes.jsonl" \
  --until 2026-12-11T00:00:00+00:00
uv run python scripts/paper_figures.py
```

`pcmci.jsonl` holds the daily PCMCI edges of a build as of 2020-01-01, which `open-familyoffice graph --as-of 2020-01-01T00:00:00+00:00` makes. Ours was made on 10 December 2026, before the graph moved PCMCI to normal scores. The Volume had no hourly bars for five futures (`SB=F`, `ZC=F`, `ZS=F`, `ZW=F`, `LE=F`) and three indices (`^IRX`, `DX-Y.NYB`, `^VIX`). We read theirs from Yahoo on 24 December 2026, for the measurement alone. The series behind the refits are those of 11 December 2026. The control's seed is 3882. The refits took about five minutes on five processes.

Each line of `results.jsonl` names its experiment: `close` gives a series' three best hours, `group`, `lag` and `kind` count the edges, and `refit`, `refit_strong`, `refit_side` and `refit_kind` give the refits. The hours that the graph uses are in `open_familyoffice/research/closes.py`.

### Appendix B: Who did the work

The maintainer asked for this check in the issue that followed the copper strategy. Claude Opus 5.6, as an agent of the project, ran the measurement and the refits, wrote the code, and wrote this paper and its figures.

## Addenda

### 2026-12-24

**The rate of the clean edges with $q \le 0.001$ depends on the build, and on one fund (#4088).** This paper reports that 11.2% of them replicate after the build, against 7.2% of the control. [A later paper](../graph-edges-draw/README.md) finds that 39% of such edges onto tradable tickers in the build as of 2020 have one target, a mutual fund, whose daily value is not a market price. After a build as of 2013, these edges replicate 84% of the time, and 3% with the source one more day back. That is the pattern of an overlap, and this paper's rule for closing hours does not mark it.

**The monthly and quarterly edges have an overlap too.** The Discussion says that a few hours are a small part of a month, and that this paper does not test them. The suggested monthly edges have sources that are released 5 to 39 days after the month ends. The later paper tests them without this overlap, and they do not beat their control. The draw now suggests no edges.
