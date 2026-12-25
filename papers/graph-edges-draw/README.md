# Should a Dependency Graph Suggest Trades? The Strongest Links Do Not Clearly Beat Like Links After the Search

A graph of which series predict which can suggest trades. This project offered its strongest links to the authors of new strategies: those onto a tradable price with an adjusted p-value of at most 0.001. The choice rested on a replication rate of 54%, and much of the daily links' part of it came from closes taken at different hours. We ask whether any of the suggested links hold once every known overlap in time is removed. We refit the links of two builds of the graph, as of 2013 and 2020, on the seven years after each. The control is links from the same source, at the same lag, that were not discoveries. Monthly links have an overlap of their own, because a macroeconomic value is released 5 to 39 days after its month ends. With the source one more month back, 26% of the listed monthly links replicate after 2020, against 31% of their control. Daily links seem to do well after 2013, at 29% against 5%. However, 31% of them have one target, a mutual fund, and without it the rate is 5%, the same as the control's. As the project lists them, daily links replicate 6% and 9% of the time, against 6% and 7%. We set the decision rule before we saw the rates. Read as first written, on every strong link, it keeps the daily links, but only because of the fund. We then read it on the listed links, after we had seen the rates, and no frequency passes. The project no longer suggests links from its graph.

**Status:** Published 2026-12-24. Changes since are in the addenda at the end.

## Introduction

A search over many pairs of series produces a list of links in which the past of one series predicts another. The natural next step is to trade the best of them. This step assumes that the links with the strongest evidence are the ones most likely to last. The assumption is easy to state and seldom tested on the exact list that a trader would receive.

This project took that step. Its dependency graph tests every ordered pair of about 290 market and macroeconomic series. When an author of a new strategy asks for ideas, a random draw listed up to five of the graph's links onto the tickers of the chosen market. The list held 236 links: 139 daily, 95 monthly and 2 quarterly. Its cut, an adjusted p-value of at most 0.001, was chosen because that group [replicated best after the build](../graph-edges-out-of-time/README.md), at 54%.

A later study [explained much of that number for daily links](../graph-edges-clock/README.md). The daily closes of two markets can be hours apart, and the news between them then appears to flow from the later market to the earlier one. Without such pairs, daily links with the same small p-values replicated 11% of the time, against 7% of links that were never discoveries. The study did not test the monthly and quarterly links, and it left open whether the remaining daily links deserve their place. Our contributions are:

- A test of the listed links at each frequency, against a control of the same source, lag and frequency.
- Evidence that the monthly links have an overlap of their own, from the delay between a month's end and its release, and a refit without it.
- A second build date, as of 2013, whose test window ends before the years on which the project judges strategies.
- Evidence that one mutual fund accounts for nearly all of the daily links' apparent success after 2013.
- A decision that the project suggests no links. The thresholds of its rule were set in advance, and the group of links that it reads was changed after the rates were seen.

The work bears on question 8 of the project's [research questions](../../docs/research-questions.md), which asks which series help to predict which.

## Related work

The usual safeguard of a large search is a correction for its size. Benjamini and Hochberg (1995) control the expected share of false discoveries among all discoveries, and the graph applies their procedure to all of its tests. Their proof assumes independent tests, which the graph's are not. Harvey and Liu (2020) show that the choice of a correction also changes how many true effects are missed. Both treat errors of chance. A fault in the timing of the data is not such an error: it is present on every date, so its p-value is small for a good reason that has no use to a trader.

A second line of work asks what happens to a predictor after it is found. McLean and Pontiff (2016) find that the returns of published predictors of stocks fall after their samples end, and fall further after publication. Welch and Goyal (2008) show that popular predictors of the equity premium would not have helped an investor out of sample. Our question is close to theirs, with two differences. The links here come from a mechanical search and not from authors, and we compare each link with others that share its source. The comparison matters, because a series such as consumer prices had an unusual path after 2020, and many prices may appear to follow it for that reason alone.

Three earlier papers of this project tested the graph after its build. The first found that links onto tradable tickers replicate 20% of the time. [A study of five build dates](../graph-edges-build-dates/README.md) found that daily Granger links replicated 2.5 to 4.8 times as often as their control over the five years after each date. The third found the overlap of closing hours, which both earlier results contain. This paper is the first to test the list itself with that overlap removed.

## Method

**The graph and its links.** The graph reads daily prices from Yahoo Finance and economic series from FRED, the database of the Federal Reserve Bank of St. Louis. A pair is tested at the slower frequency of its two series. The Granger test at lag $L$ regresses the target's change on its own last $L$ changes and the source's last $L$ changes:

$$
Y_t = \alpha + \sum_{k=1}^{L} \beta_k Y_{t-k} + \sum_{k=1}^{L} \gamma_k X_{t-k} + \varepsilon_t ,
$$

where $X$ is the source and $Y$ the target. The errors allow for heteroskedasticity and autocorrelation (Newey & West, 1987). The link's sign is that of $\sum_k \gamma_k$, and its p-value tests that every $\gamma_k$ is 0. The adjusted p-value is its *q-value*. A link is a *discovery* when $q \le 0.10$. It is *usable* when it is also stable in sign over three periods and a held-out one, and when its source does not close later than its target.

**The list.** A *candidate* is a usable link onto a tradable ticker, at the one lag of its pair with the smallest q-value. The *strong* candidates have $q \le 0.001$. The *listed* links are the strong ones that the project's rule keeps: at most three sources for each target, the smallest q-values first. The daily groups below hold the pairs whose closing hours are known and do not overlap. The few daily pairs with an unknown hour are in the results file.

**Two builds and two windows.** The first build uses the data known on 1 January 2020, and its links are refitted on 2020 to 10 December 2026. The project judges a strategy that rests on a link on those same years. A rule chosen on them alone would be selected on its own test window. The second build is therefore as of 1 January 2013, and its links are refitted on 2013 to 2019.

**Replication.** A refitted link *replicates* when it has the build's sign and $p < 0.05$. Each link is refitted twice: as built, and with the source moved one more period back.

**The control.** For each candidate, the control is the links onto tradable tickers from the same source, at the same lag and frequency, that were not discoveries. At most 40 are drawn at random for each source and lag. The *lift* is the candidates' rate of replication less the mean of their controls' rates. The control thus has the same mix of sources and lags as the candidates.

**The interval.** Links from one source share its shocks. We therefore draw whole sources with replacement, 10,000 times, and report the 2.5% and 97.5% points of the lift. The draw does not vary the control's sample, and it does not allow for targets that move together, so the intervals are probably too narrow.

**The rule.** We published the rule on the project's issue before we computed any rate. A frequency keeps its links when the lift is above 0 after both builds, and its 95% interval excludes 0 after at least one. Daily links are read as built. Monthly links are read with the extra month, for the reason in the next section. A frequency with fewer than ten links is dropped. The rule was written for all strong candidates. After we saw the rates, we applied it to the listed links instead, and the section on daily links gives the reason and both readings.

## Can a strategy know a monthly source in time?

All 97 of the monthly and quarterly links on the project's list run from a FRED series to a price. The graph reads each value at the end of the month or quarter that it describes. This choice prevents a lag in publication from appearing as a lag in the economy. However, it also means that a link does not say what was known when.

The difference is large at a lag of one month. We measured the days from the end of each period to the first release of its value, for the periods since 2015, from the release dates that [FRED's archive](../../docs/literature/fred-api-point-in-time.md) keeps. The median is 5 days for payrolls and unemployment, 12.5 days for US consumer prices, 17 days for euro area prices, 11 to 15 days for the interbank rates on the list, and 39 days for vehicle miles. The source of the two quarterly links, a survey of bank lending, is released within its quarter and has no such overlap. A link at a lag of one month from consumer prices relates December's prices to January's return, and nearly half of January has passed before December's prices are published. A trader could not have held the position for the whole month that the test measures.

The test of this overlap is the one that the earlier study used for closing hours. When the source moves one more month back, its value is public before the target's month starts, except for vehicle miles, whose delay is longer than a month. The refit then measures something that a strategy could trade.

## Do the monthly links hold?

They do not hold better than like links (Table 1). As built, 34.7% of the 95 listed monthly links replicate after 2020, which looks high beside a daily rate of 9%. But their control replicates 32.8% of the time. With the extra month the listed links fall to 26.3%, below the control's 31.2%, and the lift is −4.8 points with an interval from −9.8 to +2.9.

**Table 1.** The listed links by build and frequency. *Extra* means that the source is one more period back. The rates are the shares that replicate, and the lift is in percentage points. The rows that the rule reads are in bold.

| Build | Frequency | Refit | Links | Sources | Rate | Control | Lift | 95% interval |
|---|---|---|---|---|---|---|---|---|
| 2013 | **Daily** | **as built** | 141 | 62 | 6.4% | 5.5% | +0.9 | −2.8 to +4.7 |
| 2013 | Daily | extra | 141 | 62 | 7.8% | 3.7% | +4.1 | −1.0 to +10.0 |
| 2013 | Monthly | as built | 36 | 4 | 8.3% | 7.4% | +0.9 | −16.9 to +40.8 |
| 2013 | **Monthly** | **extra** | 36 | 4 | 13.9% | 10.1% | +3.8 | −3.2 to +40.0 |
| 2020 | **Daily** | **as built** | 138 | 65 | 9.4% | 6.9% | +2.5 | −1.1 to +7.0 |
| 2020 | Daily | extra | 138 | 65 | 8.7% | 5.9% | +2.8 | −1.0 to +7.7 |
| 2020 | Monthly | as built | 95 | 15 | 34.7% | 32.8% | +1.9 | −9.7 to +16.9 |
| 2020 | **Monthly** | **extra** | 95 | 15 | 26.3% | 31.2% | −4.8 | −9.8 to +2.9 |

The high control explains why the raw rate misleads. A third of the monthly links that were never discoveries also replicate after 2020. The test has about 80 months, and the sources include the consumer prices of the United States and the euro area and nine interbank rates. These series may share one swing in inflation and interest rates after 2020. When a source has one large swing, its regression can be significant for many targets at once, which may explain the control's rate. The 95 links have 15 sources, and these sources are related, so they are far fewer than 95 separate findings.

After 2013, the 36 monthly links come from only 4 sources, and 27 of them from US consumer prices. Their lift with the extra month is positive, but its interval runs from −3.2 to +40.0 points. The monthly links therefore fail the rule on both of its conditions: the lift is negative after 2020, and neither interval excludes 0.

The weekly and quarterly groups have too few links to test. The list holds four weekly links after 2013 and none after 2020, and two quarterly links after each build. We drop both for that reason, and not because they were shown to fail.

## Do the daily links hold?

The first answer appeared to be yes. Of all the strong daily candidates of 2013, 29.2% of 366 replicate, against 4.9% of the control. Of those of 2020, 11.3% of 417 do, against 7.9%. Both lifts are above 0, and both intervals exclude 0, so the rule would keep the daily links.

![After the 2013 build, 29% of the strongest daily links replicate, and 5% do without the links onto one mutual fund](media/fund.svg)

**Figure 1.** The strong daily links as built, after each build. The solid bars are the links, and the pale bars their control. The animation adds every pair, then the pairs onto one mutual fund, then the pairs without it.

A lift of 24 points after 2013 is out of line with the 3 points after 2020, so we looked for what carried it. Of the 366 links, 112 have the same target (Figure 1). It is the Vanguard High-Yield Corporate Fund, the only mutual fund in the project's registry. A mutual fund has no market price. Its daily value is a net asset value, computed once a day from the prices of its bonds. After 2013, 83.9% of the links onto the fund replicate, against 3.9% of their control. With the source one more day back, 2.7% do.

After 2013, this resembles the signature that the earlier study found for closing hours: a high rate that vanishes with one extra day. We infer that some of the bonds' prices were stale, so that the stock market's move of one day entered the fund's value on the next. We did not test this cause. After 2020 the pattern is gone. The fund is the target of 163 of the 417 links, and 12.3% of them replicate, against 9.8% of their control. We do not know why it stopped. Whatever the cause, the 112 links are one fact about one series. Without the fund, 5.1% of the remaining 254 links replicate after 2013, against 5.4% of the control. The lift is −0.2 points.

The count of 112 also shows that the strong candidates are the wrong group to judge. The project's list keeps at most three links onto a target, so the fund could fill three places and not 112. The listed links are what an author of a strategy receives. We therefore read the rule on them, with the fund still included.

![No frequency's listed links clearly beat their control after either build](media/lifts.svg)

**Figure 2.** The lift of the listed links over their control, with its 95% interval, after each build. The names in bold are the refits that the rule reads.

The listed daily links fail the rule (Figure 2). Their lift is +0.9 points after 2013 and +2.5 points after 2020. Both are positive, but neither interval excludes 0. Without the fund, the lifts are −0.4 and +2.8 points, and the result is the same.

## Is any part of the daily graph better?

Three other groups deserve a report, because each could be read as support for the daily links. The first is every strong pair without the fund. After 2020 its lift is +4.0 points, with an interval from +0.5 to +7.7. After 2013 it is −0.2 points. The rule asks for both builds because one good window is common among several tries, and this group has only one.

The second is the links from FRED's yields to stocks. After 2020, 15.8% of 57 replicate, against 6.8% of the control. With one more day, none does. After 2013 the lift is +2.9 points, and its interval includes 0. These links come from 5 to 7 yields of neighbouring maturities, which are close to one source.

The third is the weaker candidates, with $0.001 < q \le 0.10$. Without the fund, 7.7% of 2,140 replicate after 2013, against 5.0%, and 8.4% of 1,942 after 2020, against 7.4%. The lifts are +2.8 points, with an interval from +1.6 to +4.0, and +1.1 points, with an interval from −0.4 to +2.5. This group meets the letter of the rule. We do not add it to the list, for three reasons. The rule was set for the strong links, and this group is one of several that we looked at afterwards. More than nine in ten of its links fail to replicate. Its lift is gone with one more day, at −0.1 and −0.5 points. The result does suggest that the daily graph holds either a small amount of information about the next day or another fault in timing, and that a smaller q-value does not mark where it is.

## Discussion

The two frequencies look strong for different reasons. The raw rate of the monthly links after 2020 is high, but it is as high for links that nobody would have chosen, perhaps because the sources share one swing. This is so even as built, before the overlap of the release dates is removed. The raw rate of the daily links after 2013 is high because of one fund. In each case the rate was correct, and what it lacked was the right comparison.

The results also change the reading of the q-value. The first study found that a smaller q-value ranks the links by their chance to replicate. Among links onto tradable tickers with no known overlap, the strong daily links without the fund replicate 5.1% and 10.6% of the time, and the weak ones 7.7% and 8.4%. The order is not stable. One possible reason is that a fault in timing can give very small q-values, so that a strict cut collects such faults first. The closing hours are one, and the fund's value may be another. There may be more.

**What the project does now.** The draw suggests no links. The code that chooses them stays, with an empty list of frequencies, so a frequency that passes the same test on a later build can return. The graph itself is still built each month, and an author may still read it as a map. A strategy that rests on a link is still judged only on the data after the build that found it. Two follow-up issues ask the graph to mark links whose source is released late, and links onto a fund's stale value.

**What this does not say.** The absence of a clear lift is not proof of no lift. The interval of the listed daily links after 2020 reaches +7.0 points. A real lift of two or three points is consistent with both builds. But such a lift would mean that about 9 of 10 suggestions fail, and a replicated link is still not a trade that pays its costs.

## Limitations

- **The rule was changed after the rates were seen.** It was written for all strong candidates, on which the daily links pass. We moved it to the listed links after we found the fund. Either change alone, to the listed links or to the strong links without the fund, leads to the same decision. A reader who holds to the first reading would keep the daily links.
- **Two builds.** The windows of 2013 to 2019 and 2020 to 2026 do not overlap, but the builds do: the second reads all of the first's data.
- **Members chosen in 2026.** The series are those that the project had registered by 2026, in both builds, so the set carries hindsight.
- **Low power at monthly frequency.** A window has about 80 months, and the links have 4 and 15 sources.
- **The intervals are approximate.** They allow for shared sources, and not for shared targets or for the control's sample.
- **The extra period removes real information too.** A real lead of one month, traded in the days after a release, would be partly lost. A daily test from each release date would keep it.
- **Unknown closing hours.** Seven strong daily pairs have a source or a target with no known hour, and the daily groups leave them out.
- **Replication is not profit.** We measured no returns and no costs.

## Conclusion

We asked whether a dependency graph should suggest trades from its strongest links. After two builds, with the known overlaps in time removed or bounded, the listed links do not clearly beat links from the same sources that were never discoveries. The monthly links replicate no more often than their control after 2020 once their release dates are respected. The daily links' success after 2013 was nearly all one mutual fund. Without it, the strong daily links beat their control after 2020 and not after 2013. The project has therefore stopped suggesting links. For any similar search, the practical lesson is to compare each selected link with unselected links of the same source, and to ask which single series carries a good result before trusting it.

## References

- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
- Harvey, C. R., & Liu, Y. (2020). *False (and missed) discoveries in financial economics*. Journal of Finance, 75(5), 2503–2553. [doi.org/10.1111/jofi.12951](https://doi.org/10.1111/jofi.12951).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Welch, I., & Goyal, A. (2008). *A comprehensive look at the empirical performance of equity premium prediction*. Review of Financial Studies, 21(4), 1455–1508. [doi.org/10.1093/rfs/hhm014](https://doi.org/10.1093/rfs/hhm014).

## Appendices

### Appendix A: Reproduce

The series are private: they stay on the project's Modal Volume, and only counts and rates are published. Stage the two datasets that the graph reads and the build as of 2020 that the Volume keeps. Build the graph as of 2013 in a store of its own. Then run the study:

```bash
STAGE=$(mktemp -d /tmp/ofo-graph-XXXXXX); mkdir -p "$STAGE/observations" "$STAGE/s2013"
modal volume get open-familyoffice-data observations/yahoo-finance "$STAGE/observations/"
modal volume get open-familyoffice-data observations/fred "$STAGE/observations/"
modal volume get open-familyoffice-data graphs/all-2020-01-01.jsonl "$STAGE/"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
ln -s "$STAGE/observations" "$STAGE/s2013/observations"
uv run open-familyoffice graph --store "$STAGE/s2013" --as-of 2013-01-01T00:00:00+00:00
uv run python scripts/graph_draw_edges.py --store "$STAGE" \
  --build "$STAGE/s2013/graphs/all.jsonl" 2020-01-01T00:00:00+00:00 \
  --build "$STAGE/all-2020-01-01.jsonl" 2026-12-11T00:00:00+00:00
uv run python scripts/paper_figures.py
```

We built the graph of 2013 on 24 December 2026 with the Granger method only, which this paper needs. It holds 303,050 links. The series are those that the project read from its Volume on 11 December 2026. We ran the refits of the two builds separately, and wrote the results from both with the script's own functions. The seed of the control and of the intervals is 4088.

Each line of `results.jsonl` names its experiment. `pairs` is every candidate of a group, `listed` the links that the project's rule keeps, and `nav` the links onto the fund. `pairs_no_nav` and `listed_no_nav` leave the fund out. `kind` and `source` split the strong pairs, and `delay` gives the release delays. The rule is in `open_familyoffice/research/suggested_edges.py`.

### Appendix B: Who did the work

The maintainer asked the question in the issue that followed the study of closing hours. Claude Opus 5.6, as an agent of the project, set the rule, wrote the code, ran the build and the refits, and wrote this paper and its figures.

## Addenda

### 2026-12-26

**The graph now marks the links whose source is released late (#4111).** A link is no longer usable when its source is released after the target's period starts. The Granger test at any lag reads the last period, so the mark covers all of the monthly links onto tradable tickers in the build as of 2020. It does not cover the source of the two listed quarterly links, which is released within its quarter. Of the usable weekly, monthly and quarterly Granger links onto any series, the mark takes 860 of 2,317 in the build as of 2020. In the build of 15 December 2026, it takes 1,373 of 3,104.

The mark does not say that the delay makes these links. With the source one more month back, they replicated about as often as their control. It says that a strategy could not trade the whole of a link as it was measured.

**What did not change.** The marked links are still tested, stored and counted in the correction for multiple testing. The project already suggested no links, so no draw changes. The script of this paper keeps the links that it chose before the mark, so its numbers can still be reproduced. The delays that the graph uses are in `open_familyoffice/research/releases.py`, and `scripts/graph_release_measure.py` measures them. They count from the date on which the graph reads a value. For a weekly series, that is the Sunday of its week.

**The graph now marks the links onto a stale price (#4112).** The paper inferred that the fund's bonds had stale prices, and did not test it. We have now measured how each of the 286 daily series answers the stock market, in 1993 to 2012, 2013 to 2019, and 2020 to 2026. A difference in closing hours can delay an answer by one day at most, so we looked at the answer two days late. The fund has one in all three windows, with t-statistics of 10.0, 4.6 and 2.9, and its daily changes have autocorrelations of 0.42, 0.27 and 0.30. This supports the inference. One other series passes the same rule: the yield of Baa corporate bonds less the ten-year Treasury yield, which nobody can trade. No exchange-traded fund passes, including those that go days without a trade. We set the rule after we had seen these figures.

A daily or weekly link onto either series is no longer usable. The mark takes 1,117 of the 8,225 usable links in the build as of 2020, and 1,222 of 10,248 in the build of 15 December 2026. It takes 164 of the 421 strong daily pairs onto tradable tickers in the build as of 2020. The paper's counts of 163 and 417 leave out the few pairs whose closing hours are not known.

The measurement does not explain why the links onto the fund stopped replicating after 2020. The fund's price was still stale then. The marked links are still tested, stored and counted, and the paper's script still keeps them. The two series are in `open_familyoffice/research/stale_prices.py`, and `scripts/graph_stale_measure.py` holds the rule.
