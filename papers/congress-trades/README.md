# Does Buying What Members of Congress Bought Beat the Market After the Filing?

Members of Congress must disclose their stock trades within 45 days, and anyone can follow those trades once the reports appear. We ask whether following them can work for an investor who only sees the public filing. We take 28,641 disclosed stock purchases and 29,433 sales filed by 359 members of both chambers from January 2014 to November 2026. We enter each at the close of the first trading day after its filing, and measure its return over SPY after costs. Nine trials, fixed before any price was read, cross three holds (20, 60 and 120 trading days) with three weights (equal, by amount and by member). No trial rejects the null under Holm's correction: the purchases' means range from −0.80% to −0.08%, and the smallest one-sided p-value is 0.58. Purchases do no better than the same members' sales, and no better than random tickers drawn on the same filing days. The purchases' best outcomes are also smaller than random tickers' at the 95th and 99th percentiles. Against random tickers of the same size, book-to-market and momentum, the purchases still show no edge, and their 99th percentile stays below the null's at 60 and 120 days. In an exploratory split, Senate purchases beat House purchases at 20 and 120 days, but the edge rests on a few senators with many trades, and it goes when each senator counts once. The result fits Belmont et al. (2022), who find no edge for purchases after the STOCK Act even at the trade date.

**Status:** Preprint. Work left: #1766 (returns from the trade date to the filing date, which would tell the paper's first two explanations apart).

## Introduction

Since the STOCK Act of 2012, each member of Congress files a Periodic Transaction Report within 45 days of a stock trade by the member, a spouse or a dependent child. The reports are public, and a member's trades get wide attention when they precede news that moves the stock. Funds and apps now sell portfolios that follow the disclosed trades. The question for an investor is simple. Members may know more than the market, but the investor learns of each trade only when its report is filed, often weeks later. Does any edge survive that delay, and the costs of trading on it?

Earlier studies answer a different question. They measure returns from the trade date, which no outside investor could use, and most of them use data from before the STOCK Act. Their results also disagree, as the related work below shows. A test from the filing date, on recent data, with the design fixed in advance, is what an investor would need, and earlier work leaves it open.

This paper makes four contributions:

- a test of disclosed purchases from the day after their filing, net of costs, on 2014 to 2026 data from both chambers.
- nine trials of hold and weight, fixed in code before any price was read, with Holm's correction across them.
- two comparisons beyond the market: the same members' sales, and random tickers drawn on the same filing days.
- a comparison of the tails with random tickers, as Belmont et al. (2022) did from the trade date.
- an exploratory split of the House and the Senate.

The question is part of #814 in [`docs/research-questions.md`](../../docs/research-questions.md).

## Related work

Four studies frame the question, and they disagree about whether members of Congress beat the market. Ziobrowski et al. (2004) studied the Senate's trades from 1993 to 1998 and found that purchases beat the market by about 0.85% a month, trade-weighted, from the trade date. Ziobrowski et al. (2011) found a smaller edge in the House, in the odd years from 1985 to 2001, of about 0.55% a month trade-weighted. Equally weighted, neither of its alphas was significant. Both studies dated each trade at its execution, while the reports came out from five to 17 months later. Eggers and Hainmueller (2013) rebuilt members' whole portfolios for 2004 to 2008 and found the opposite: Congress's portfolios trailed the market by about 2.8% a year. Belmont et al. (2022) used the STOCK Act's reports from 2012 to 2020 and found no edge for purchases, and only a modest one for sales, which they judge likely similar to the costs of trading. Their House purchases trailed industry-size benchmarks by 0.24% at three months and 0.49% at a year, from the trade date.

This paper is closest to Belmont et al. (2022), and differs from it in three ways. First, it enters each trade at the filing, not at the trade, so it measures what an outside investor can capture. Second, it takes costs off each trade. Third, it fixes its trials in advance and accounts for their number. The random-ticker comparison follows Belmont et al. (2022), who drew random stocks of the same size, book-to-market and momentum. Ours draws from all tickers with prices, which is a weaker match, and the Limitations section says what that changes.

## Method

**The data.** The trades come from the House Clerk's and the Senate's public disclosure sites, which the project pulls as its `congress-trades` dataset (#814, #1167). The sample is every report filed from 2014-01-03 to 2026-11-29: 48,673 House trades and 12,762 Senate trades. No trades come from reports filed in 2012 or 2013. Of 61,435 disclosed trades, 2,861 are options or other assets and 500 are exchanges, which leaves 28,641 stock purchases and 29,433 stock sales. They come from 359 members, 296 in the House and 63 in the Senate, in 669 filing weeks. A purchase's report was filed a median of 27 days after the trade, with quartiles of 16 and 37 days. The prices are Yahoo Finance's daily adjusted closes. Of 4,008 traded tickers, 2,876 have prices, and the rest are mostly delisted.

**Bad prices.** Yahoo gives some foreign and over-the-counter symbols adjusted closes near zero or below it, such as $-7 \times 10^{-24}$. A return from such a price can be thousands of percent. So a daily adjusted close at or below USD 0.01 counts as missing. From mid-2013 on, 16 tickers have such closes, under 78 events. The rule is for each day, not for each ticker, because some large firms' adjusted closes go below a cent only in the 1980s and 1990s. This rule was added after the first run on this sample, and the section *Fixed in advance* gives what it changed.

**An event.** Each disclosed trade is an event. It is entered at the close of the first trading day after its report's filing date, and held for $N$ trading days. Its abnormal return is

$$
a_i = \frac{P_{i,t+N}}{P_{i,t}} - \frac{B_{t+N}}{B_t} - c_i
$$

where $P_{i,t}$ is the stock's adjusted close on the entry day $t$, $B_t$ is SPY's, and $c_i$ is the round trip's cost. The cost is two commissions at Interactive Brokers' fixed rate on a USD 10,000 order, plus 5 basis points of spread on each side. An event with no price at entry or exit is left out.

**The weights.** A trial's mean is $\bar a = \sum_i w_i a_i / \sum_i w_i$, with one of three weights. The *equal* weight gives each trade 1. The *amount* weight gives each trade the midpoint of its disclosed amount range, such as USD 8,000.50 for USD 1,001 to 15,000. The *member* weight gives each member's trades one share in total, so each member counts once.

**The test.** Each trial tests, one-sided, whether the purchases' mean $\bar a$ is above zero. Trades filed in the same week overlap in time, so the standard error is clustered by filing week, with the factor $G/(G-1)$ for $G$ clusters. The p-value is from the normal. Holm's step-down correction runs across the nine trials, at a family-wise level of 5%. The nine trials cross the holds of 20, 60 and 120 trading days with the three weights.

**The comparisons.** The sales of the same trial are the first comparison. Their difference from the purchases is tested two-sided, with the two errors combined as if independent. The second comparison is a null of random tickers. In each of 1,000 draws, each purchase's ticker is replaced by one drawn at random from the tickers with a return from the same entry day. The trial's p-value against the null is the share of draws with a mean at or above the purchases' mean. The draws use the seed 976. For each hold, the purchases' 95th and 99th percentiles are also compared with the draws'.

**The exploratory splits.** Purchases by the member alone are compared with purchases by a spouse, a joint account or a child, at 60 days with the equal weight. House purchases are compared with Senate purchases at each hold, with the equal weight, and each chamber's mean is also given with the member weight. These splits are not counted in Holm's correction. The committee split waits for a dataset of committees.

**Fixed in advance.** The trials, the measure, the costs, the null and its seed were posted on #976 and committed in `scripts/congress_buys.py` before any price was pulled. The first version of this paper ran them on reports from April 2018, nearly all from the House, because the earlier reports were not yet parsed. This version runs the same trials on the full sample from 2014 (#1386), so its results are a second look at the same design, not a new test. The paper reports every trial, and no trial was added or changed after a run. Two things changed after the data were seen. The first is the chamber split, which is exploratory. The second is the floor on bad prices. Before the floor, the sales' 120-day mean with the equal weight was +3.75%, with a standard error of 2.73, and the random tickers' mean at that hold was +18.9%. Three sales of one over-the-counter symbol, with returns of up to 45,500%, made most of the sales' mean, and bad prices among the random tickers made most of the null's. With the floor, the purchases' means moved by at most 0.24 percentage points, and no trial rejected under Holm's correction either way. The project's ledger records both runs. Figure 1 is animated because its argument is the order of the paths over time.

## Do purchases beat the market after the filing?

The question is whether the average disclosed purchase, bought the day after its filing, earns more than SPY after costs. Table 1 gives each trial. No trial comes near the 5% level: the smallest one-sided p-value is 0.58, for the amount weight at 20 days, and Holm's correction rejects none of the nine. All nine means are negative, from −0.08% at 20 days to −0.80% for the member weight at 120 days. So, on the full sample, the purchases trailed SPY after costs in every trial, although by less than their errors.

**Table 1.** Each trial's mean net return over SPY, in percent, with its clustered standard error in brackets. The p-values for purchases are one-sided, above zero. The difference from sales is two-sided. The null's mean is that of 1,000 draws of random tickers on the same days, and its p-value is the share of draws at or above the purchases' mean.

| Hold (days) | Weight | Purchases, % | p | Sales, % | Difference, % | p | Null mean, % | p against null |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | equal | −0.08 (0.12) | 0.74 | −0.06 (0.17) | −0.02 | 0.93 | +0.35 | 0.93 |
| 20 | amount | −0.08 (0.37) | 0.58 | −0.14 (0.41) | +0.06 | 0.91 | +0.22 | 0.59 |
| 20 | member | −0.16 (0.32) | 0.70 | −0.04 (0.32) | −0.12 | 0.79 | +0.40 | 0.66 |
| 60 | equal | −0.26 (0.21) | 0.89 | −0.16 (0.27) | −0.10 | 0.77 | +0.57 | 0.96 |
| 60 | amount | −0.40 (0.60) | 0.75 | −0.54 (0.58) | +0.14 | 0.86 | +0.45 | 0.67 |
| 60 | member | −0.69 (0.61) | 0.87 | −0.28 (0.51) | −0.41 | 0.61 | +0.48 | 0.91 |
| 120 | equal | −0.58 (0.32) | 0.97 | −0.36 (0.38) | −0.22 | 0.66 | +1.39 | 1.00 |
| 120 | amount | −0.32 (0.81) | 0.65 | +0.45 (1.20) | −0.77 | 0.59 | +1.59 | 0.70 |
| 120 | member | −0.80 (0.88) | 0.82 | +0.33 (0.98) | −1.13 | 0.39 | +0.83 | 0.87 |

Figure 1 shows how the gap builds up, before costs and with the equal weight. Purchases stay within 0.15 percentage points of SPY for the first 60 days, with a peak of +0.14% at day 24, and fall below zero from day 48. They then drift down to −0.45% at 120 days. That drift is small against the trades' noise, and only the equal weight at 120 days has an interval that nearly excludes zero, on the side below it.

**Figure 1.** The mean return over SPY, before costs, of purchases and sales from the day after the filing. Both paths stay within about half a percentage point of zero.

![Two lines over 120 trading days after the filing, for purchases and for sales. Both stay within about half a percentage point of zero, below it at the end.](media/path.svg)

## Do purchases beat the same members' sales?

If members knew which stocks would rise, their purchases should beat their sales, whatever the market did. Table 1's difference column tests that. No difference is significant: the smallest two-sided p-value is 0.39. In seven of the nine trials the purchases did worse than the sales, by up to 1.13 percentage points for the member weight at 120 days. Figure 1 shows the same with the equal weight: the two paths stay together for 60 days, and the sales end higher, at −0.22% against −0.45%. The result is what the absence of information predicts. Purchases and sales then earn the same, up to noise.

## Do purchases beat random tickers on the same days?

A purchase could trail SPY only because the stocks that members trade trail SPY in those years. The random-ticker null asks a different question: does a member's choice of stock beat a random choice on the same day? Figure 2 shows each trial with its null. The null's mean is positive in all nine trials, from +0.22% to +1.59%. So the average priced ticker beat SPY in these years, and members' purchases did worse than a random choice in every trial. The purchases' p-values against the null are 0.59 or more, and 1.00 for the equal weight at 120 days, where no draw had a mean as low as the purchases'.

**Figure 2.** Each trial's purchase mean, after costs, with its 95% interval, against the random tickers' mean with two standard deviations. The ranges of the amount and member weights are wide, because those weights put much of the mean on a few trades.

![Nine pairs of marks, one per trial of hold and weight. Each purchase mean's interval crosses zero, and each sits within or below the random draws' range.](media/trials.svg)

The tails tell the same story as the means. Belmont et al. (2022) asked whether members find the rare stocks with very large gains, and compared the percentiles of their purchases with random stocks'. Table 2 does the same from the filing date. In every hold, the purchases' 95th and 99th percentiles are below the random tickers', and no draw has smaller tails than the purchases. Members' purchases are thus less extreme than random picks, which fits a tilt to large, stable firms. It does not fit an edge in finding winners.

**Table 2.** The 95th and 99th percentiles of purchases' net returns over SPY, against the mean of the same percentile in 1,000 draws of random tickers. The p-value is the share of draws at or above the purchases' value.

| Hold (days) | 95th, purchases | 95th, random | p | 99th, purchases | 99th, random | p |
| --- | --- | --- | --- | --- | --- | --- |
| 20 | 13.8% | 15.7% | 1.00 | 27.4% | 34.4% | 1.00 |
| 60 | 24.6% | 27.8% | 1.00 | 47.0% | 64.6% | 1.00 |
| 120 | 35.5% | 42.7% | 1.00 | 74.9% | 106.9% | 1.00 |

## Does a matched null change the comparison?

The null above draws from every priced ticker, and many of those are small and volatile. Belmont et al. (2022) drew random stocks of the same size, book-to-market and momentum. This section does the same from the filing date. It was added after the results above were known (#1764), so it is a robustness test, not a pre-registered trial.

**The match.** On each entry day, the priced tickers are sorted into 125 cells, as Daniel et al. (1997) do. The sorts run in sequence: size quintiles, then book-to-market quintiles within each, then momentum quintiles within both. Size is the day's traded close times the latest share count filed by then. Book-to-market is the latest stockholders' equity filed by then, over size. Both come from the SEC's XBRL company facts, as filed. Momentum is the return from 252 to 21 trading days before entry. Each purchase's stand-in is drawn from its own cell on that day, with the seed 976 and 1,000 draws. Negative book equity is kept, in the lowest book-to-market group.

**The sample.** The match runs on the same events, prices and floor as Tables 1 and 2. A purchase needs a CIK in the SEC's list of current tickers, both XBRL values and a year of prices. Of the 2,876 priced tickers, 2,034 have a CIK. That leaves 18,021 of 24,296 priced purchases at 20 days, and 17,375 of 23,461 at 120. ETFs, foreign filers and delisted companies drop out. Table 3 gives both nulls on these same purchases, so the only difference between the two is the match.

**Table 3.** Each trial's purchases that the match keeps, with their mean net return over SPY in percent and its clustered standard error. Each null's mean is that of 1,000 draws, and its p-value is the share of draws at or above the purchases' mean.

| Hold (days) | Weight | Purchases | Mean, % | Unmatched null, % | p | Matched null, % | p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | equal | 18,021 | +0.02 (0.14) | +0.29 | 0.57 | +0.21 | 0.66 |
| 20 | amount | 18,021 | −0.08 (0.47) | +0.26 | 0.59 | −0.14 | 0.41 |
| 20 | member | 18,021 | +0.20 (0.32) | +0.08 | 0.24 | +0.07 | 0.26 |
| 60 | equal | 17,894 | −0.07 (0.23) | +0.53 | 0.69 | +0.01 | 0.25 |
| 60 | amount | 17,894 | −0.66 (0.77) | +0.64 | 0.71 | −0.57 | 0.46 |
| 60 | member | 17,894 | +0.43 (0.62) | +0.27 | 0.27 | +0.29 | 0.35 |
| 120 | equal | 17,375 | −0.11 (0.35) | +1.32 | 0.98 | +0.20 | 0.51 |
| 120 | amount | 17,375 | −0.39 (1.06) | +1.48 | 0.68 | −0.38 | 0.51 |
| 120 | member | 17,375 | +0.89 (0.91) | +0.78 | 0.33 | +0.78 | 0.40 |

The match narrows the null, as the Limitations expected. The matched null's means lie from −0.57% to +0.78%, where the unmatched ones reach +1.48%. Its spread is also smaller. For the amount weight at 120 days, the draws' standard deviation falls from 5.0 percentage points to 1.6. So part of the unmatched null's positive means came from small, volatile stocks, not from stock choice in general. Against the sharper null, the purchases still show no edge. The smallest p-value is 0.25, for the equal weight at 60 days, and no trial comes near the 5% level before any correction.

**Table 4.** The 95th and 99th percentiles of the matched purchases' net returns over SPY, against the mean of the same percentile in each null's draws. The p-value is the share of matched draws at or above the purchases' value.

| Hold (days) | 95th, purchases | 95th, unmatched | 95th, matched | p | 99th, purchases | 99th, unmatched | 99th, matched | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | 13.5% | 15.7% | 14.1% | 1.00 | 27.2% | 34.4% | 28.1% | 0.95 |
| 60 | 24.3% | 27.8% | 24.3% | 0.51 | 47.9% | 64.6% | 51.4% | 1.00 |
| 120 | 35.4% | 42.6% | 36.1% | 0.85 | 74.3% | 106.8% | 81.4% | 1.00 |

Table 4 changes part of Table 2's result. Against the matched null, the purchases' 95th percentile is within 0.7 percentage points of random picks' in each hold, where the unmatched gap is up to 7.2 points. At 20 days, each matched draw's 95th percentile is still above the purchases'. So most of the smaller 95th percentile in Table 2 came from the tilt to large, stable firms, as that section suggested. The 99th percentile stays below the matched null's at 60 and 120 days, by 3.5 and 7.1 points, and at least 99.5% of draws at those holds have a larger one. Even within their own cells, members' purchases miss the rarest large gains more often than random picks do. They show no sign of an edge in finding winners.

## Do members' own purchases differ from their families'?

This split is exploratory, and is not counted in Holm's correction. At 60 days with the equal weight, the members' own 11,125 priced purchases trailed SPY by 0.43% (standard error 0.32). The 12,998 purchases by a spouse, a joint account or a child trailed it by 0.11% (0.25). The difference of −0.33 percentage points has a two-sided p-value of 0.42. So the data show no sign that trades in a family member's name carry more information than the member's own.

## Do Senate purchases differ from House purchases?

The two chambers could differ, because senators sit on fewer, broader committees and the earlier studies of each chamber found different edges (Ziobrowski et al., 2004, 2011). This split is exploratory: it was planned only after the first version's results were known, and it is not counted in Holm's correction. Table 5 gives each chamber's purchases at each hold.

**Table 5.** Each chamber's purchases, with their mean net return over SPY in percent and its clustered standard error in brackets. The equal weight is the split's measure, and the difference is two-sided. The member weight gives each member's purchases one share in total.

| Hold (days) | House purchases | House, equal, % | Senate purchases | Senate, equal, % | Difference, % | p | House, member, % | Senate, member, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | 19,890 | −0.20 (0.13) | 4,406 | +0.47 (0.24) | −0.67 | 0.014 | −0.25 (0.35) | +0.31 (0.60) |
| 60 | 19,733 | −0.34 (0.24) | 4,390 | +0.10 (0.41) | −0.43 | 0.36 | −0.82 (0.68) | +0.04 (1.15) |
| 120 | 19,446 | −0.88 (0.34) | 4,015 | +0.86 (0.65) | −1.74 | 0.017 | −0.85 (0.99) | −0.55 (1.71) |

With the equal weight, Senate purchases beat House purchases at 20 days, by 0.67 percentage points (p = 0.014), and at 120 days, by 1.74 points (p = 0.017). At 60 days the gap is smaller and not significant. The Senate's own mean is +0.47% at 20 days, with a one-sided p-value of 0.025, and +0.86% at 120 days, with one of 0.09. The House's purchases trail SPY in each hold.

The member weight shows where the Senate's gap comes from. About 4,400 Senate purchases come from 38 senators, and one of them filed 22% of them. When each senator counts once, the Senate's mean falls to +0.31% at 20 days and to −0.55% at 120 days, and neither is far from zero. So the equal-weight gap rests on a few senators who trade often, not on senators as a group. A split that was chosen after the data, with three holds, a p-value near 0.015 and a mean carried by a few members, suggests where to look next. It does not show that following the Senate's filings would beat the market.

## Discussion

The nine trials, the two comparisons and the tails agree: an investor who bought what members of Congress disclosed, on the day after each filing, would not have beaten SPY from 2014 to 2026. The purchases did no better than the same members' sales, or than random tickers on the same days. The first version of this paper, on reports from 2018 on, nearly all from the House, found the same. Its one hint, positive means with the amount weight, did not survive the longer sample, where all nine means are negative.

Three explanations fit a null at the filing date. The first is that members have no edge, as Belmont et al. (2022) find from the trade date, and Eggers and Hainmueller (2013) find in members' whole portfolios. The second is that any edge is spent by the time the report is filed, a median of 28 days later. This paper cannot tell these two apart, because it does not measure returns from the trade date. The third is that an edge exists in a part of the sample that the averages hide, such as one chamber, a few members or a committee's industries. The owner split found nothing. The chamber split found Senate purchases ahead of House purchases, but the member weight places that gap on a few senators, which fits the third explanation for a few members, not for a chamber. The committee split waits for a dataset of committees.

The result also bears on the products that sell copies of members' trades. A back-test that dates each trade at its execution measures returns that no outside investor could capture. This paper trades on the filing date instead, and counts every member's trades. Under that design, the copy did not beat the index from 2014 to 2026. This does not test the trade-date design of Ziobrowski et al. (2004, 2011), so it neither confirms nor refutes their earlier results.

## Limitations

- **The sample starts in 2014, and is mostly the House.** No trades come from reports filed in 2012 or 2013, the first two years of the STOCK Act. The Senate gives 19% of the events, so its means have errors about twice the House's.
- **Survivorship.** Yahoo has no prices for 1,132 of the 4,008 traded tickers, which are mostly delisted. Losers are more often delisted, so the missing events likely bias both purchases and sales up. The comparison of purchases with sales is less affected than either mean.
- **The main null is not matched on size.** Table 1's null draws from every priced ticker, which includes many small and volatile stocks. That explains its wide ranges and positive means. The matched null in Tables 3 and 4 fixes this. It leaves out about a quarter of the purchases, those with no CIK or no XBRL values, mostly ETFs, foreign filers and delisted companies. Its cells come from the traded tickers, not from every listed stock.
- **The benchmark is SPY, not a factor model.** A tilt to large firms, to technology or to momentum would show in the abnormal return. A factor model would separate such tilts from stock choice.
- **The difference from sales ignores their overlap.** Purchases and sales share filing weeks, so the error of their difference treats them as independent and is approximate.
- **Bad prices.** The floor of USD 0.01 removes the worst of Yahoo's adjusted closes, but a bad close above the floor would stay. The floor was set after the first run on this sample.
- **The amounts are ranges.** The amount weight uses each range's midpoint. The open top range uses its lower end.
- **Parsing.** The trades come from parsed PDF and web reports. A scanned report gives no trades. The parser's error rate on the rows it reads was not measured.

## Conclusion

Buying the stocks that members of Congress disclosed, on the day after each filing, did not beat SPY from 2014 to 2026, after costs. None of nine trials, fixed in advance, rejects the null under Holm's correction, and all nine means are negative. The purchases did no better than the same members' sales, or than random tickers on the same days, and their best outcomes were smaller than random picks'. Against random tickers of the same size, book-to-market and momentum, the means still show no edge. Senate purchases did better than House purchases in an exploratory split, but only when a few senators with many trades carry the mean. The result fits Belmont et al. (2022), who found no edge from the trade date. For both chambers from 2014 to 2026, the public filings gave an outside investor no edge to trade on.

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
mkdir <staging> && (cd <staging> && modal volume get open-familyoffice-data congress .)
uv run python scripts/congress_buys_run.py --staging <staging>
uv run python scripts/paper_figures.py
```

The matched null (#1764) has its own run. It pulls each company's share count and stockholders' equity from the SEC's XBRL company facts into `congress-matched` in the pull cache, and writes `matched.jsonl`. It needs `SEC_USER_AGENT`, a name and a contact for the SEC:

```bash
uv run python scripts/congress_matched_run.py --staging <staging>
```

The run pulls each ticker's prices into the local pull cache (`~/.cache/open-familyoffice/backtests/shared`), records the nine trials in a ledger beside it, and writes `results.jsonl`. The null's draws use the seed 976. Prices that Yahoo revises later can move the results slightly. The results here are from prices pulled on 2026-12-04.

### The models' part

An agent built on Claude Opus 5.5 proposed the design from the issue's plan and the four reviews, wrote the code and ran it, and wrote this paper. Another agent built on the same model ran it again on the full sample from 2014, found the bad prices and added the floor and the chamber split. The maintainer chose to run the first pull of the data, and to pull it locally rather than on Modal.
