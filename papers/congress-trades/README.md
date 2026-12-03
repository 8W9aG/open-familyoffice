# Does Buying What Members of Congress Bought Beat the Market After the Filing?

Members of Congress must disclose their stock trades within 45 days, and anyone can follow those trades once the reports appear. We ask whether following them can work for an investor who only sees the public filing. We take 13,951 disclosed stock purchases and 15,069 sales filed by 260 members from April 2018 to November 2026, enter each at the close of the first trading day after its filing, and measure its return over SPY after costs. Nine trials, fixed before any price was read, cross three holds (20, 60 and 120 trading days) with three weights (equal, by amount and by member). No trial rejects the null under Holm's correction: the purchases' means range from −1.22% to +1.42%, and the smallest one-sided p-value is 0.13. Purchases do no better than the same members' sales, and no better than random tickers drawn on the same filing days. The purchases' best outcomes are also smaller than random tickers' at the 95th and 99th percentiles. Against random tickers of the same size, book-to-market and momentum, the purchases still show no edge, and only their 99th percentile stays below the null's. The result fits Belmont et al. (2022), who find no edge for purchases after the STOCK Act even at the trade date.

**Status:** Preprint. Work left: #1386 (re-run on the full 2014–2026 House and 2012–2026 Senate data from #1167, with the chamber split).

## Introduction

Since the STOCK Act of 2012, each member of Congress files a Periodic Transaction Report within 45 days of a stock trade by the member, a spouse or a dependent child. The reports are public, and a member's trades get wide attention when they precede news that moves the stock. Funds and apps now sell portfolios that follow the disclosed trades. The question for an investor is simple. Members may know more than the market, but the investor learns of each trade only when its report is filed, often weeks later. Does any edge survive that delay, and the costs of trading on it?

Earlier studies answer a different question. They measure returns from the trade date, which no outside investor could use, and most of them use data from before the STOCK Act. Their results also disagree, as the related work below shows. A test from the filing date, on recent data, with the design fixed in advance, is what an investor would need, and earlier work leaves it open.

This paper makes four contributions:

- a test of disclosed purchases from the day after their filing, net of costs, on 2018 to 2026 data.
- nine trials of hold and weight, fixed in code before any price was read, with Holm's correction across them.
- two comparisons beyond the market: the same members' sales, and random tickers drawn on the same filing days.
- a comparison of the tails with random tickers, as Belmont et al. (2022) did from the trade date.

The question is part of #814 in [`docs/research-questions.md`](../../docs/research-questions.md).

## Related work

Four studies frame the question, and they disagree about whether members of Congress beat the market. Ziobrowski et al. (2004) studied the Senate's trades from 1993 to 1998 and found that purchases beat the market by about 0.85% a month, trade-weighted, from the trade date. Ziobrowski et al. (2011) found a smaller edge in the House, in the odd years from 1985 to 2001, of about 0.55% a month trade-weighted. Equally weighted, neither of its alphas was significant. Both studies dated each trade at its execution, while the reports came out from five to 17 months later. Eggers and Hainmueller (2013) rebuilt members' whole portfolios for 2004 to 2008 and found the opposite: Congress's portfolios trailed the market by about 2.8% a year. Belmont et al. (2022) used the STOCK Act's reports from 2012 to 2020 and found no edge for purchases, and only a modest one for sales, which they judge likely similar to the costs of trading. Their House purchases trailed industry-size benchmarks by 0.24% at three months and 0.49% at a year, from the trade date.

This paper is closest to Belmont et al. (2022), and differs from it in three ways. First, it enters each trade at the filing, not at the trade, so it measures what an outside investor can capture. Second, it takes costs off each trade. Third, it fixes its trials in advance and accounts for their number. The random-ticker comparison follows Belmont et al. (2022), who drew random stocks of the same size, book-to-market and momentum. Ours draws from all tickers with prices, which is a weaker match, and the Limitations section says what that changes.

## Method

**The data.** The trades come from the House Clerk's and the Senate's public disclosure sites, which the project pulls as its `congress-trades` dataset (#814). The House's reports filed from 2014 to 2017 gave no parsed trades, none came from 2012 or 2013, and the Senate's site stopped the pull after 250 reports (#1167). So the sample is House reports from 2018-04-18 to 2026-11-29, with a small Senate part. Of 29,950 disclosed trades, 752 are options or other assets and 178 are exchanges, which leaves 13,951 stock purchases and 15,069 stock sales. They come from 260 members, in 442 filing weeks. A purchase's report was filed a median of 28 days after the trade, with quartiles of 18 and 41 days. The prices are Yahoo Finance's daily adjusted closes. Of 2,766 traded tickers, 2,275 have prices, and the rest are mostly delisted.

**An event.** Each disclosed trade is an event. It is entered at the close of the first trading day after its report's filing date, and held for $N$ trading days. Its abnormal return is

$$
a_i = \frac{P_{i,t+N}}{P_{i,t}} - \frac{B_{t+N}}{B_t} - c_i
$$

where $P_{i,t}$ is the stock's adjusted close on the entry day $t$, $B_t$ is SPY's, and $c_i$ is the round trip's cost. The cost is two commissions at Interactive Brokers' fixed rate on a USD 10,000 order, plus 5 basis points of spread on each side. An event with no price at entry or exit is left out.

**The weights.** A trial's mean is $\bar a = \sum_i w_i a_i / \sum_i w_i$, with one of three weights. The *equal* weight gives each trade 1. The *amount* weight gives each trade the midpoint of its disclosed amount range, such as USD 8,000.50 for USD 1,001 to 15,000. The *member* weight gives each member's trades one share in total, so each member counts once.

**The test.** Each trial tests, one-sided, whether the purchases' mean $\bar a$ is above zero. Trades filed in the same week overlap in time, so the standard error is clustered by filing week, with the factor $G/(G-1)$ for $G$ clusters. The p-value is from the normal. Holm's step-down correction runs across the nine trials, at a family-wise level of 5%. The nine trials cross the holds of 20, 60 and 120 trading days with the three weights.

**The comparisons.** The sales of the same trial are the first comparison. Their difference from the purchases is tested two-sided, with the two errors combined as if independent. The second comparison is a null of random tickers. In each of 1,000 draws, each purchase's ticker is replaced by one drawn at random from the tickers with a return from the same entry day. The trial's p-value against the null is the share of draws with a mean at or above the purchases' mean. The draws use the seed 976. For each hold, the purchases' 95th and 99th percentiles are also compared with the draws'.

**The exploratory split.** Purchases by the member alone are compared with purchases by a spouse, a joint account or a child, at 60 days with the equal weight. This split is not counted in Holm's correction. The chamber split waits for the Senate data (#1167), and the committee split for a dataset of committees.

**Fixed in advance.** The trials, the measure, the costs, the null and its seed were posted on #976 and committed in `scripts/congress_buys.py` before any price was pulled. The paper reports every trial, and no trial was added or changed after the run. Figure 1 is animated because its argument is the order of the paths over time.

## Do purchases beat the market after the filing?

The question is whether the average disclosed purchase, bought the day after its filing, earns more than SPY after costs. Table 1 gives each trial. No trial comes near the 5% level: the smallest one-sided p-value is 0.13, for the amount weight at 120 days, and Holm's correction rejects none of the nine. The equal and member weights give negative means in each hold, from −0.22% at 20 days to −1.22% at 60 days. Only the amount weight gives positive means, from +0.53% to +1.42%, and their intervals hold zero.

**Table 1.** Each trial's mean net return over SPY, in percent, with its clustered standard error in brackets. The p-values for purchases are one-sided, above zero. The difference from sales is two-sided. The null's mean is that of 1,000 draws of random tickers on the same days, and its p-value is the share of draws at or above the purchases' mean.

| Hold (days) | Weight | Purchases, % | p | Sales, % | Difference, % | p | Null mean, % | p against null |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | equal | −0.22 (0.16) | 0.92 | −0.19 (0.18) | −0.03 | 0.91 | +0.21 | 0.93 |
| 20 | amount | +0.53 (0.59) | 0.18 | +0.54 (0.47) | −0.02 | 0.98 | +0.03 | 0.26 |
| 20 | member | −0.67 (0.39) | 0.96 | −0.16 (0.42) | −0.51 | 0.37 | +0.13 | 0.95 |
| 60 | equal | −0.41 (0.33) | 0.89 | −0.28 (0.35) | −0.13 | 0.79 | +0.41 | 0.81 |
| 60 | amount | +0.85 (0.82) | 0.15 | −0.18 (0.66) | +1.03 | 0.33 | +0.25 | 0.31 |
| 60 | member | −1.22 (0.81) | 0.93 | −0.61 (0.62) | −0.61 | 0.55 | +1.00 | 0.97 |
| 120 | equal | −0.63 (0.55) | 0.87 | −0.42 (0.53) | −0.21 | 0.78 | +1.66 | 1.00 |
| 120 | amount | +1.42 (1.26) | 0.13 | +1.66 (1.50) | −0.24 | 0.90 | +1.94 | 0.39 |
| 120 | member | −1.01 (1.08) | 0.83 | +0.79 (1.05) | −1.80 | 0.23 | +2.24 | 0.92 |

Figure 1 shows how the gap builds up, before costs and with the equal weight. Purchases stay within 0.2 percentage points of SPY for the first 40 days, with a peak of +0.17%, and then drift down to −0.49% at 120 days. That drift is small against the trades' noise, and the intervals in Table 1 hold zero throughout.

**Figure 1.** The mean return over SPY, before costs, of purchases and sales from the day after the filing. Both paths stay within about half a percentage point of zero.

![Two lines over 120 trading days after the filing, for purchases and for sales. Both stay within about half a percentage point of zero, below it at the end.](media/path.svg)

## Do purchases beat the same members' sales?

If members knew which stocks would rise, their purchases should beat their sales, whatever the market did. Table 1's difference column tests that. No difference is significant: the smallest two-sided p-value is 0.23. In eight of the nine trials the purchases did worse than the sales, by up to 1.80 percentage points for the member weight at 120 days. Figure 1 shows the same with the equal weight: the two paths cross several times, and the sales end higher, at −0.28% against −0.49%. The result is what the absence of information predicts. Purchases and sales then earn the same, up to noise.

## Do purchases beat random tickers on the same days?

A purchase could trail SPY only because the stocks that members trade trail SPY in those years. The random-ticker null asks a different question: does a member's choice of stock beat a random choice on the same day? Figure 2 shows each trial with its null. The null's mean is positive in all nine trials, from +0.03% to +2.24%. So the average priced ticker beat SPY in these years, and members' purchases did worse than a random choice in most trials. The purchases' p-values against the null are 0.26 or more, and 0.92 or more for the equal and member weights at 120 days.

**Figure 2.** Each trial's purchase mean, after costs, with its 95% interval, against the random tickers' mean with two standard deviations. The ranges of the amount and member weights are wide, because those weights put much of the mean on a few trades.

![Nine pairs of marks, one per trial of hold and weight. Each purchase mean's interval crosses zero, and each sits within or below the random draws' range.](media/trials.svg)

The tails tell the same story as the means. Belmont et al. (2022) asked whether members find the rare stocks with very large gains, and compared the percentiles of their purchases with random stocks'. Table 2 does the same from the filing date. In every hold, the purchases' 95th and 99th percentiles are below the random tickers', and no draw has smaller tails than the purchases. Members' purchases are thus less extreme than random picks, which fits a tilt to large, stable firms. It does not fit an edge in finding winners.

**Table 2.** The 95th and 99th percentiles of purchases' net returns over SPY, against the mean of the same percentile in 1,000 draws of random tickers. The p-value is the share of draws at or above the purchases' value.

| Hold (days) | 95th, purchases | 95th, random | p | 99th, purchases | 99th, random | p |
| --- | --- | --- | --- | --- | --- | --- |
| 20 | 15.1% | 16.9% | 1.00 | 28.6% | 35.9% | 1.00 |
| 60 | 27.5% | 30.2% | 1.00 | 51.4% | 69.3% | 1.00 |
| 120 | 41.2% | 46.5% | 1.00 | 84.4% | 117.9% | 1.00 |

## Does a matched null change the comparison?

The null above draws from every priced ticker, and many of those are small and volatile. Belmont et al. (2022) drew random stocks of the same size, book-to-market and momentum. This section does the same from the filing date. It was added after the results above were known (#1764), so it is a robustness test, not a pre-registered trial.

**The match.** On each entry day, the priced tickers are sorted into 125 cells, as Daniel et al. (1997) do. The sorts run in sequence: size quintiles, then book-to-market quintiles within each, then momentum quintiles within both. Size is the day's traded close times the latest share count filed by then. Book-to-market is the latest stockholders' equity filed by then, over size. Both come from the SEC's XBRL company facts, as filed. Momentum is the return from 252 to 21 trading days before entry. Each purchase's stand-in is drawn from its own cell on that day, with the seed 976 and 1,000 draws. Negative book equity is kept, in the lowest book-to-market group.

**The sample.** The trades on the Volume were re-read with #1167's fuller data after this paper's run. So this section uses a larger sample in the same window and under the same rules: 43,505 events and 20,995 purchases by 309 members. A purchase needs a CIK in the SEC's list of current tickers, both XBRL values and a year of prices. That leaves 13,953 of 18,544 priced purchases at 20 days, and 13,309 of 17,712 at 120. ETFs, foreign filers and delisted companies drop out. Table 3 gives both nulls on these same purchases, so the only difference between the two is the match.

**Table 3.** Each trial's purchases that the match keeps, with their mean net return over SPY in percent and its clustered standard error. Each null's mean is that of 1,000 draws, and its p-value is the share of draws at or above the purchases' mean.

| Hold (days) | Weight | Purchases | Mean, % | Unmatched null, % | p | Matched null, % | p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | equal | 13,953 | +0.08 (0.18) | +0.51 | 0.51 | +0.18 | 0.20 |
| 20 | amount | 13,953 | +0.43 (0.55) | +0.28 | 0.36 | −0.18 | 0.14 |
| 20 | member | 13,953 | +0.40 (0.40) | +0.19 | 0.20 | +0.05 | 0.11 |
| 60 | equal | 13,827 | −0.13 (0.28) | +0.67 | 0.69 | −0.16 | 0.12 |
| 60 | amount | 13,827 | +0.01 (0.89) | +0.99 | 0.56 | 0.00 | 0.42 |
| 60 | member | 13,827 | +0.43 (0.75) | +0.50 | 0.31 | +0.20 | 0.22 |
| 120 | equal | 13,309 | −0.30 (0.43) | +3.95 | 0.98 | +0.01 | 0.37 |
| 120 | amount | 13,309 | +0.59 (1.25) | +14.45 | 0.65 | −0.05 | 0.37 |
| 120 | member | 13,309 | +1.20 (1.08) | +3.08 | 0.36 | +0.67 | 0.22 |

The match does what the Limitations expected. The matched null's means lie from −0.18% to +0.67%, near zero, where the unmatched ones reach +14.45%. Its spread is also much smaller. For the amount weight at 120 days, the draws' standard deviation falls from 143 percentage points to 2.0. So the unmatched null's large positive means came from a few extreme small stocks, not from stock choice in general. Against the sharper null, the purchases still show no edge. The smallest p-value is 0.11, for the member weight at 20 days, and no trial comes near the 5% level before any correction.

**Table 4.** The 95th and 99th percentiles of the matched purchases' net returns over SPY, against the mean of the same percentile in each null's draws. The p-value is the share of matched draws at or above the purchases' value.

| Hold (days) | 95th, purchases | 95th, unmatched | 95th, matched | p | 99th, purchases | 99th, unmatched | 99th, matched | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | 14.8% | 16.9% | 15.1% | 0.81 | 28.8% | 37.2% | 30.1% | 0.91 |
| 60 | 26.4% | 29.9% | 26.0% | 0.18 | 51.4% | 70.6% | 55.2% | 0.97 |
| 120 | 38.6% | 46.1% | 38.8% | 0.62 | 78.3% | 119.8% | 89.7% | 1.00 |

Table 4 changes part of Table 2's result. Against the matched null, the purchases' 95th percentile is no longer below random picks': it is within 0.4 percentage points in each hold. So the smaller 95th percentile in Table 2 came from the tilt to large, stable firms, as that section suggested. The 99th percentile stays below the matched null's at 60 and 120 days, by 3.8 and 11.4 points, and no draw at 120 days has a smaller one. Even within their own cells, members' purchases miss the rarest large gains more often than random picks do. They show no sign of an edge in finding winners.

## Do members' own purchases differ from their families'?

This split is exploratory, and is not counted in Holm's correction. At 60 days with the equal weight, the members' own 6,419 priced purchases trailed SPY by 0.63% (standard error 0.43). The 6,025 purchases by a spouse, a joint account or a child trailed it by 0.17% (0.48). The difference of −0.47 percentage points has a two-sided p-value of 0.47. So the data show no sign that trades in a family member's name carry more information than the member's own.

## Discussion

The nine trials, the two comparisons and the tails agree: an investor who bought what members of Congress disclosed, on the day after each filing, would not have beaten SPY from 2018 to 2026. The purchases did no better than the same members' sales, or than random tickers on the same days. The amount weight gives the only positive means, but their intervals are wide and their difference from sales is near zero. That pattern fits a few large trades in stocks that rose with the market, not an edge.

Three explanations fit a null at the filing date. The first is that members have no edge, as Belmont et al. (2022) find from the trade date, and Eggers and Hainmueller (2013) find in members' whole portfolios. The second is that any edge is spent by the time the report is filed, a median of 28 days later. This paper cannot tell these two apart, because it does not measure returns from the trade date. The third is that an edge exists in a part of the sample that the averages hide, such as one chamber, a few members or a committee's industries. Only the owner split was tested here, and it found nothing. The chamber and committee splits wait for #1167 and for a committee dataset.

The result also bears on the products that sell copies of members' trades. A back-test that dates each trade at its execution measures returns that no outside investor could capture. This paper trades on the filing date instead, and counts every member's trades. Under that design, the copy did not beat the index from 2018 to 2026. This does not test the trade-date design of Ziobrowski et al. (2004, 2011), so it neither confirms nor refutes their earlier results.

## Limitations

- **The sample starts in 2018, and is mostly the House.** The parser reads no trades from the House's reports of 2014 to 2017, none came from 2012 or 2013, and the Senate's site stopped the pull after 250 reports (#1167). The result may not hold for the Senate, or for the years from 2012 to April 2018.
- **Survivorship.** Yahoo has no prices for 491 of the 2,766 traded tickers, which are mostly delisted. Losers are more often delisted, so the missing events likely bias both purchases and sales up. The comparison of purchases with sales is less affected than either mean.
- **The main null is not matched on size.** Table 1's null draws from every priced ticker, which includes many small and volatile stocks. That explains its wide ranges and positive means. The matched null in Tables 3 and 4 fixes this. It runs on a larger sample, and it leaves out the 25% of purchases with no CIK or no XBRL values, mostly ETFs, foreign filers and delisted companies. Its cells come from the traded tickers, not from every listed stock.
- **The benchmark is SPY, not a factor model.** A tilt to large firms, to technology or to momentum would show in the abnormal return. A factor model would separate such tilts from stock choice.
- **The difference from sales ignores their overlap.** Purchases and sales share filing weeks, so the error of their difference treats them as independent and is approximate.
- **The amounts are ranges.** The amount weight uses each range's midpoint. The open top range uses its lower end.
- **Parsing.** The trades come from parsed PDF and web reports. A scanned report gives no trades. The parser's error rate on the rows it reads was not measured.

## Conclusion

Buying the stocks that members of Congress disclosed, on the day after each filing, did not beat SPY from 2018 to 2026, after costs. None of nine trials, fixed in advance, rejects the null under Holm's correction. The purchases did no better than the same members' sales, or than random tickers on the same days, and their best outcomes were smaller than random picks'. Against random tickers of the same size, book-to-market and momentum, the means still show no edge. The result fits Belmont et al. (2022), who found no edge from the trade date. For this sample, mostly the House from 2018 to 2026, the public filings gave an outside investor no edge to trade on.

## References

- Belmont, W., Sacerdote, B., Sehgal, R., & Van Hoek, I. (2022). *Do senators and house members beat the stock market? Evidence from the STOCK Act*. Journal of Public Economics, 207, 104602. [doi.org/10.1016/j.jpubeco.2022.104602](https://doi.org/10.1016/j.jpubeco.2022.104602).
- Daniel, K., Grinblatt, M., Titman, S., & Wermers, R. (1997). *Measuring mutual fund performance with characteristic-based benchmarks*. The Journal of Finance, 52(3), 1035–1058. [doi.org/10.1111/j.1540-6261.1997.tb02724.x](https://doi.org/10.1111/j.1540-6261.1997.tb02724.x).
- Eggers, A. C., & Hainmueller, J. (2013). *Capitol losses: The mediocre performance of congressional stock portfolios*. The Journal of Politics, 75(2), 535–551. [doi.org/10.1017/S0022381613000194](https://doi.org/10.1017/S0022381613000194).
- Ziobrowski, A. J., Boyd, J. W., Cheng, P., & Ziobrowski, B. J. (2011). *Abnormal returns from the common stock investments of members of the U.S. House of Representatives*. Business and Politics, 13(1), 1–22. [doi.org/10.2202/1469-3569.1308](https://doi.org/10.2202/1469-3569.1308).
- Ziobrowski, A. J., Cheng, P., Boyd, J. W., & Ziobrowski, B. J. (2004). *Abnormal returns from the common stock investments of the U.S. Senate*. Journal of Financial and Quantitative Analysis, 39(4), 661–676. [doi.org/10.1017/S0022109000003161](https://doi.org/10.1017/S0022109000003161).

## Appendices

### Reproduce

The trades are on the project's private Modal Volume. Copy them to a local folder, then run the test and draw the figures:

```bash
modal volume get open-familyoffice-data congress <staging>
uv run python scripts/congress_buys_run.py --staging <staging>
uv run python scripts/paper_figures.py
```

The matched null (#1764) has its own run. It pulls each company's share count and stockholders' equity from the SEC's XBRL company facts into `congress-matched` in the pull cache, and writes `matched.jsonl`. It needs `SEC_USER_AGENT`, a name and a contact for the SEC:

```bash
uv run python scripts/congress_matched_run.py --staging <staging>
```

The run pulls each ticker's prices into the local pull cache (`~/.cache/open-familyoffice/backtests/shared`), records the nine trials in a ledger beside it, and writes `results.jsonl`. The null's draws use the seed 976. Prices that Yahoo revises later can move the results slightly.

### The models' part

An agent built on Claude Opus 5.5 proposed the design from the issue's plan and the four reviews, wrote the code and ran it, and wrote this paper. The maintainer chose to run the first pull of the data, and to pull it locally rather than on Modal.
