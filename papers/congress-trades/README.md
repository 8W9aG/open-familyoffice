# Does Buying What Members of Congress Bought Beat the Market After the Filing?

Members of Congress must disclose their stock trades within 45 days, and anyone can follow those trades once the reports appear. We ask whether following them can work for an investor who only sees the public filing. We take 28,641 disclosed stock purchases and 29,433 sales filed by 359 members of both chambers from January 2014 to November 2026. We enter each at the close of the first trading day after its filing, and measure its return over SPY after costs. Nine trials, fixed before any price was read, cross three holds (20, 60 and 120 trading days) with three weights (equal, by amount and by member). No trial rejects the null under Holm's correction: the purchases' means range from −0.80% to −0.08%, and the smallest one-sided p-value is 0.58. Purchases do no better than the same members' sales, and no better than random tickers drawn on the same filing days. The purchases' best outcomes are also smaller than random tickers' at the 95th and 99th percentiles. Against random tickers of the same size, book-to-market and momentum, drawn with equal chance or in proportion to market value, the purchases still show no edge. In an exploratory split, Senate purchases beat House purchases at 20 and 120 days, but the edge rests on a few senators with many trades, and it goes when each senator counts once. Measuring from the trade date itself (not tradable, an upper bound) also rejects zero of nine trials. Equal- and member-weighted purchases trail SPY before filing (−0.25% and −1.02%) and at every hold, while amount-weighted purchases show only a noisy pre-filing gain (+0.54%, p = 0.024) that fades before disclosure. Post-filing returns fall with filing delay at 60 and 120 days, but that slope comes from late filings trailing SPY rather than prompt filings beating it. The result fits Belmont et al. (2022), who find no edge for purchases after the STOCK Act even at the trade date.

**Status:** Preprint. Work left: #1765 (factor-model alphas and an error for purchases minus sales that allows for their overlap).

## Introduction

Since the STOCK Act of 2012, each member of Congress files a Periodic Transaction Report within 45 days of a stock trade by the member, a spouse or a dependent child. The reports are public, and a member's trades get wide attention when they precede news that moves the stock. Funds and apps now sell portfolios that follow the disclosed trades. The question for an investor is simple. Members may know more than the market, but the investor learns of each trade only when its report is filed, often weeks later. Does any edge survive that delay, and the costs of trading on it?

Earlier studies answer a different question. They measure returns from the trade date, which no outside investor could use, and most of them use data from before the STOCK Act. Their results also disagree, as the related work below shows. A test from the filing date, on recent data, with the design fixed in advance, is what an investor would need, and earlier work leaves it open.

This paper makes six contributions:

- a test of disclosed purchases from the day after their filing, net of costs, on 2014 to 2026 data from both chambers.
- nine trials of hold and weight, fixed in code before any price was read, with Holm's correction across them.
- two comparisons beyond the market: the same members' sales, and random tickers drawn on the same filing days.
- a comparison of the tails with random tickers, as Belmont et al. (2022) did from the trade date.
- an exploratory split of the House and the Senate.
- a trade-date and filing-delay decay diagnostic (not tradable, an upper bound) that separates no edge from an edge spent before disclosure.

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

**The match.** On each entry day, the priced tickers are sorted into 125 cells using the sequential sort order of Daniel et al. (1997): size quintiles, then book-to-market quintiles within each, then momentum quintiles within both. Size is the day's traded close times the latest share count filed by then. Book-to-market is the latest stockholders' equity filed by then, over size. Both come from the SEC's XBRL company facts, as filed. Momentum is the return from 252 to 21 trading days before entry. In the baseline matched null, each purchase's stand-in is drawn with equal chance from its own cell on that day, with the seed 976 and 1,000 draws. To test whether equal-chance draws give small stocks inside a cell too much weight, we add one value-weighted robustness run (#1807). It draws each stand-in from its cell with chance in proportion to its market value on that entry day (1,000 draws, seed 976). Both matched nulls are post-hoc robustness tests, not pre-registered trials.

**Differences from Daniel et al. (1997).** Although our sort order follows Daniel et al. (1997), the matched null differs from their 125 characteristic benchmark portfolios in six ways:

- **Size breakpoints.** Daniel et al. (1997) set size quintiles on NYSE stocks alone, whereas we split all tickers with a cell into equal-count quintiles. Including smaller firms from other exchanges narrows the lower size quintiles and widens the top one.
- **Book-to-market.** Daniel et al. (1997) subtract each firm's long-term industry average, whereas we use the raw ratio. Our book value is the latest filing public on the entry day, whereas Daniel et al. (1997) assume book values from the prior calendar year's fiscal year-end are public by July.
- **Sort timing and momentum.** Daniel et al. (1997) form portfolios once a year in July, so momentum can be up to 13 months old. We re-sort on each entry day so momentum is always current.
- **Weights within a cell.** Daniel et al. (1997) use each cell's value-weighted return so very small stocks do not dominate, whereas our baseline matched null draws one ticker with equal chance. The value-weighted robustness run below addresses this difference directly.
- **The universe.** Daniel et al. (1997) sort every listed common stock meeting their data rules, whereas our cells contain only the priced tickers that members of Congress traded and that have SEC XBRL values and a year of prices.
- **Negative book equity.** We keep negative book equity in the lowest book-to-market group. Daniel et al. (1997) do not state how they treat negative book equity, describing their data rules only as similar to standard rules that leave such firms out.

**The sample.** The match runs on the same events, prices and floor as Tables 1 and 2. A purchase needs a CIK in the SEC's list of current tickers, both XBRL values and a year of prices. Of the 2,876 priced tickers, 2,034 have a CIK. That leaves 18,021 of 24,296 priced purchases at 20 days, 17,897 of 24,127 at 60 days, and 17,378 of 23,466 at 120 days. ETFs, foreign filers and delisted companies drop out. Table 3 gives all three nulls on these same purchases, so the only difference among them is the match and its cell weighting.

**Table 3.** Each trial's purchases that the match keeps, with their mean net return over SPY in percent and its clustered standard error. Each null's mean is that of 1,000 draws (unmatched, equal-chance matched, and value-weighted matched), and its p-value is the share of draws at or above the purchases' mean.

| Hold (days) | Weight | Purchases | Mean, % | Unmatched null, % | p | Matched null, % | p | Value-weighted null, % | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | equal | 18,021 | +0.02 (0.14) | +0.29 | 0.57 | +0.21 | 0.66 | +0.07 | 0.68 |
| 20 | amount | 18,021 | −0.08 (0.47) | +0.26 | 0.59 | −0.14 | 0.41 | +0.00 | 0.39 |
| 20 | member | 18,021 | +0.20 (0.32) | +0.08 | 0.24 | +0.07 | 0.26 | +0.05 | 0.24 |
| 60 | equal | 17,897 | −0.07 (0.23) | +0.53 | 0.69 | +0.02 | 0.24 | −0.06 | 0.49 |
| 60 | amount | 17,897 | −0.66 (0.77) | +0.64 | 0.71 | −0.58 | 0.47 | −0.66 | 0.49 |
| 60 | member | 17,897 | +0.43 (0.62) | +0.27 | 0.27 | +0.35 | 0.38 | +0.46 | 0.51 |
| 120 | equal | 17,378 | −0.11 (0.35) | +1.34 | 0.98 | +0.20 | 0.49 | +0.03 | 0.68 |
| 120 | amount | 17,378 | −0.39 (1.06) | +1.51 | 0.66 | −0.52 | 0.47 | −0.91 | 0.32 |
| 120 | member | 17,378 | +0.89 (0.91) | +0.85 | 0.33 | +0.80 | 0.40 | +0.85 | 0.45 |

The match narrows the null, as the Limitations expected. The equal-chance matched null's means lie from −0.58% to +0.80%, where the unmatched ones reach +1.51%. Its spread is also smaller: for the amount weight at 120 days, the draws' standard deviation falls from 5.53 percentage points to 1.59. Part of the unmatched null's positive means thus came from small, volatile stocks rather than stock choice in general. Against the equal-chance matched null, the purchases show no edge, with a smallest p-value of 0.24 (equal weight at 60 days).

Weighting each cell's stand-in draws by market value tightens the benchmark further without changing the conclusion. The value-weighted null's means lie from −0.91% to +0.85%, and for the equal-weighted trials they move close to zero (+0.07%, −0.06% and +0.03%), beside the purchases' own means (+0.02%, −0.07% and −0.11%). Removing excess weight on smaller firms inside each cell also cuts dispersion sharply. Across the three equal-weighted holds, the draws' standard deviation drops by more than half (from 0.49, 0.64 and 1.00 percentage points to 0.16, 0.21 and 0.44). For the amount weight at 120 days, it falls from 1.59 to 1.18 points. Against this sharper value-weighted benchmark, the purchases still show no edge: p-values run from 0.24 (member weight at 20 days) to 0.68, and no trial comes near the 5% level before any correction.

**Table 4.** The 95th and 99th percentiles of the matched purchases' net returns over SPY, against the mean of the same percentile in each null's 1,000 draws. Each p-value is the share of draws in the preceding matched null at or above the purchases' value.

| Hold (days) | 95th, purchases | 95th, unmatched | 95th, matched | p | 95th, value-weighted | p | 99th, purchases | 99th, unmatched | 99th, matched | p | 99th, value-weighted | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | 13.5% | 15.7% | 14.1% | 1.00 | 13.8% | 0.91 | 27.2% | 34.4% | 28.1% | 0.95 | 28.0% | 0.87 |
| 60 | 24.3% | 27.8% | 24.4% | 0.49 | 24.3% | 0.43 | 47.9% | 64.6% | 51.4% | 1.00 | 49.2% | 0.86 |
| 120 | 35.5% | 42.6% | 36.1% | 0.83 | 35.3% | 0.40 | 74.3% | 106.7% | 81.2% | 1.00 | 79.3% | 0.97 |

Table 4 changes part of Table 2's result, and value weights clarify the remainder. Against the equal-chance matched null, the purchases' 95th percentile is within 0.7 percentage points of random picks' in each hold, where the unmatched gap reaches 7.1 points. Their 99th percentile stays below the equal-chance matched null by 3.5 points at 60 days and 6.9 points at 120 days, with at least 99.7% of draws larger. Weighting stand-ins by market value brings the 95th percentile within 0.3 points of the null at every hold (p = 0.40 to 0.91). It also shrinks the 99th-percentile gap to 1.3 points at 60 days (p = 0.86) and 5.0 points at 120 days (p = 0.97). Part of the equal-chance matched null's heavier right tail therefore came from giving smaller stocks inside each cell the same draw chance as larger firms. Even under value weights, members' purchases never significantly exceed the null's right tail at any hold (p = 0.40 or more), showing no edge in finding rare winners.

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

## Do returns decay from the trade date to the filing date?

A null after the filing date leaves two explanations open: members have no edge at all, or any edge is spent during the median 27-day wait before disclosure. To separate them, this section measures returns from the trade date and from intermediate points before the filing, and fits post-filing returns against the filing delay. Every trade-date and intermediate-entry result below is **not tradable, an upper bound**, because no outside investor observes the trade before its report appears. This diagnostic was added after the filing-date results were known (#1766), so it is post-hoc rather than pre-registered.

**The dated sample.** Keeping stock purchases and sales filed from 2014-01-03 to 2026-11-29 with a plausible delay of 0 to 400 calendar days leaves 54,838 events: 26,893 purchases and 27,945 sales across 2,845 priced tickers. The filter drops 57 negative-delay date errors and 3,179 delays above 400 days. Of the kept purchases, 84.0% were filed within the STOCK Act's 45-day limit. The median delay is 27 days (quartiles 16 and 37, mean 46.2). Trade-date entry uses the close of the trade date itself (or the next trading day when the trade date falls on a weekend or holiday), and standard errors are clustered by trade week.

**Table 6.** Trade-date abnormal returns over SPY (not tradable, an upper bound), in percent, with trade-week-clustered standard errors in brackets. Net returns deduct the same round-trip cost as Table 1. Gross returns are before costs for comparison with Belmont et al. (2022) and Ziobrowski et al. (2004, 2011). Purchase p-values are one-sided above zero, and differences from sales are two-sided.

| Hold (days) | Weight | Net buys, % | p | Gross buys, % | p | Net sells, % | Net diff, % | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | equal | −0.30 (0.12) | 0.99 | −0.16 (0.12) | 0.91 | +0.05 (0.15) | −0.35 | 0.07 |
| 20 | amount | +0.35 (0.24) | 0.08 | +0.48 (0.24) | 0.024 | −0.27 (0.32) | +0.61 | 0.13 |
| 20 | member | −0.84 (0.39) | 0.98 | −0.69 (0.39) | 0.96 | −0.18 (0.35) | −0.66 | 0.21 |
| 60 | equal | −0.02 (0.22) | 0.53 | +0.12 (0.22) | 0.29 | +0.17 (0.37) | −0.18 | 0.67 |
| 60 | amount | +0.89 (0.63) | 0.08 | +1.03 (0.63) | 0.051 | −0.41 (0.52) | +1.30 | 0.11 |
| 60 | member | −0.81 (0.62) | 0.90 | −0.66 (0.62) | 0.86 | +0.19 (0.60) | −0.99 | 0.25 |
| 120 | equal | −0.42 (0.28) | 0.93 | −0.29 (0.28) | 0.84 | −0.26 (0.40) | −0.16 | 0.74 |
| 120 | amount | +0.23 (0.93) | 0.40 | +0.37 (0.93) | 0.35 | +0.27 (1.00) | −0.04 | 0.98 |
| 120 | member | −1.35 (0.76) | 0.96 | −1.21 (0.76) | 0.94 | −0.15 (0.99) | −1.20 | 0.33 |

Table 6 shows that moving entry back to the trade date does not rescue the average purchase. Zero of the nine net trade-date trials reject the null under Holm's correction. Under both the equal weight and the member weight, purchases earn negative net abnormal returns at every hold (−0.02% to −1.35%) and trail the same members' sales in every hold. Even before costs, equal-weighted purchases trail SPY at 20 days (−0.16%) and 120 days (−0.29%) and sit near zero at 60 days (+0.12%, p = 0.29). Measuring the pre-filing window directly confirms this: between the trade date and the filing entry, equal-weighted purchases trail SPY by −0.25% (standard error 0.11) before costs, and member-weighted purchases trail by −1.02% (0.44), whereas sales earn +0.14% (0.19) equal-weighted.

Only the amount weight hints at positive pre-filing movement. Large-bracket purchases gain +0.54% (standard error 0.27, one-sided p = 0.024) before costs between the trade date and the filing entry, lifting their gross trade-date means to +0.48% at 20 days and +1.03% at 60 days. Yet the amount weight puts heavy weight on a small number of large trades, so its standard errors are wide. After costs, none of the three amount-weighted trade-date means reaches the 5% level (p = 0.077 at 20 and 60 days, p = 0.40 at 120 days), and none rejects under Holm's correction. Splitting the trade-date results by chamber tests the trade-date timing of Ziobrowski et al. (2004, 2011) under our 20- to 120-day event-study design over SPY. Unlike their 255-day trade-weighted calendar-time portfolios, neither chamber beats SPY significantly here. Equal-weighted House purchases earn −0.25%, −0.07% and −0.57% net (−0.11%, +0.07% and −0.43% gross) at 20, 60 and 120 days, and Senate purchases earn −0.54%, +0.23% and +0.23% net (−0.40%, +0.37% and +0.37% gross). Weighted by member, both chambers are negative at every hold (House −0.82% to −1.40%, Senate −0.23% to −1.07%).

**Intermediate entry points.** Stepping entry across fractions of each trade's delay (0%, 25%, 50%, 75% and 100% of the trading days from trade to filing) gives the left panel of Figure 3. Equal-weighted 60-day net returns stay flat near zero throughout (−0.02%, +0.03%, +0.03%, −0.01% and −0.18%). Fixed calendar lags of 0 to 45 days after the trade show the same pattern (ranging from −0.13% to +0.03% at 60 days, and from −0.30% at lag 0 to +0.14% at lag 45 for 20 days). By contrast, amount-weighted 60-day returns fade from +0.89% (0.63) at the trade date to +0.49% (0.59) at a quarter of the delay, +0.03% (0.60) at halfway, and −0.36% (0.62) at filing, though every 95% confidence interval crosses zero. So there is no average edge decaying before disclosure, and at most an imprecise hint of pre-filing drift in large-dollar trades.

**Figure 3.** Sixty-day net abnormal returns over SPY for purchases. Left: moving entry from the trade date (not tradable) through intermediate fractions to the filing date, equal- and amount-weighted. Right: equal-weighted post-filing returns split by calendar-day filing delay. Bars show 95% clustered confidence intervals.

![Two-panel chart for 60-day net returns over SPY. Left shows equal- and amount-weighted purchase means from trade date to filing entry. Right shows post-filing means across five delay buckets, dropping sharply past 45 days.](media/decay.svg)

**Do trades filed sooner do better?** Table 7 splits post-filing equal-weighted purchase returns into five delay buckets, and the right panel of Figure 3 plots the 60-day buckets. Regressing post-filing returns on calendar delay with filing-week-clustered standard errors yields negative slopes at 60 days (−0.22% per 30 days, standard error 0.07, two-sided p = 0.0025) and at 120 days (−0.23% per 30 days, p = 0.056). The same regressions on $\ln(1 + d)$ give −0.62% (p = 0.0003) at 60 days and −0.97% (p = 0.0011) at 120 days, while the 20-day slope is near zero (−0.05% per 30 days, p = 0.19). Restricting the regression to on-time filings within 45 days keeps a negative slope at 120 days (−2.08% per 30 days, p = 0.0097) and a smaller, non-significant one at 60 days (−0.59% per 30 days, p = 0.17). In indicator tests that account for shared filing weeks, purchases filed within the 27-day median outperform slower filings by +1.05 percentage points at 60 days (p = 0.0026) and +1.56 points at 120 days (p = 0.0032). On-time filings (0–45 days) also outperform late filings (>45 days) by +1.74 points at 60 days (p = $1.6 \times 10^{-5}$) and +1.68 points at 120 days (p = 0.044).

**Table 7.** Equal-weighted post-filing net abnormal returns over SPY by calendar-day filing delay, in percent, with filing-week-clustered standard errors in brackets. The last two rows compare prompt with slower filings at the sample median (27 days) and the STOCK Act limit (45 days), using filing-week-clustered OLS on indicators.

| Delay bucket (days) | 20d, n | 20d, % | 60d, n | 60d, % | 120d, n | 120d, % |
| --- | --- | --- | --- | --- | --- | --- |
| 0–7 | 2,046 | −0.28 (0.26) | 2,041 | +0.24 (0.49) | 1,997 | +1.95 (1.25) |
| 8–15 | 3,445 | +0.13 (0.26) | 3,410 | +0.36 (0.40) | 3,373 | −0.11 (0.53) |
| 16–30 | 8,487 | +0.05 (0.18) | 8,398 | +0.21 (0.32) | 8,298 | −0.13 (0.44) |
| 31–45 | 5,260 | −0.02 (0.24) | 5,220 | −0.29 (0.32) | 5,159 | −1.42 (0.53) |
| 46–400 (late) | 3,690 | −0.40 (0.25) | 3,690 | −1.64 (0.36) | 3,290 | −1.94 (0.78) |
| $\le 27$ minus $> 27$ | 22,928 | +0.26 (0.19) | 22,759 | +1.05 (0.35) | 22,117 | +1.56 (0.53) |
| $\le 45$ minus $> 45$ | 22,928 | +0.41 (0.28) | 22,759 | +1.74 (0.40) | 22,117 | +1.68 (0.84) |

Crucially, however, Table 7 shows that this negative relationship does not mean prompt filings beat the market. Purchases filed within 27 days earn +0.07% at 20 days, +0.33% (0.29, one-sided p = 0.12) at 60 days, and +0.24% (0.42, p = 0.29) at 120 days. On-time filings within 45 days earn +0.01%, +0.10% and −0.26%. Even the fastest 0–7 day bucket earns −0.28% at 20 days, +0.24% at 60 days, and a noisy +1.95% (1.25, one-sided p = 0.059) at 120 days. The slope comes instead from the right tail of reporting delays. Purchases disclosed past 30 days, and especially late filings past the 45-day deadline, trail SPY sharply (−1.64% at 60 days, two-sided p = $4.1 \times 10^{-6}$, and −1.94% at 120 days, p = 0.013). Thus, faster disclosures avoid the drag of late filings, yet still provide no statistically significant edge over SPY after costs.

## Discussion

The nine trials, the two comparisons and the tails agree: an investor who bought what members of Congress disclosed, on the day after each filing, would not have beaten SPY from 2014 to 2026. The purchases did no better than the same members' sales, or than random tickers on the same days. The first version of this paper, on reports from 2018 on, nearly all from the House, found the same. Its one hint, positive means with the amount weight, did not survive the longer sample, where all nine means are negative.

Three explanations fit a null at the filing date. The first is that members have no edge, as Belmont et al. (2022) find from the trade date, and Eggers and Hainmueller (2013) find in members' whole portfolios. The second is that any edge is spent by the time the report is filed, a median of 27 days later. The trade-date and decay tests in Table 6 and Figure 3 separate these two: equal-weighted and member-weighted purchases trail SPY before filing and across all holds from the trade date itself, which favours the first explanation over the second. Only amount-weighted purchases show a positive, noisy pre-filing gain (+0.54%, fading toward zero by halfway to filing), and none of the nine trade-date trials rejects under Holm's correction. Likewise, although post-filing returns decline with reporting delay in Table 7, the slope reflects underperformance of late filings rather than positive alpha in prompt ones. The third explanation is that an edge exists in a part of the sample that the averages hide, such as one chamber, a few members or a committee's industries. The owner split found nothing. The chamber split found Senate purchases ahead of House purchases after filing, but the member weight places that gap on a few senators, and neither chamber beats SPY from the trade date. The committee split waits for a dataset of committees.

The result also bears on the products that sell copies of members' trades. A back-test that dates each trade at its execution measures returns that no outside investor could capture. This paper tests both dates on 2014 to 2026 data over 20 to 120 trading days: neither the tradable filing-date copy nor untradable trade-date entry beats SPY significantly in either chamber. Eggers and Hainmueller (2013) already found that Ziobrowski et al.'s (2004, 2011) trade-date edge had vanished in 2004–2008 before the STOCK Act, and our 2014–2026 trade-date results align with Belmont et al. (2022) after it.

## Limitations

- **The sample starts in 2014, and is mostly the House.** No trades come from reports filed in 2012 or 2013, the first two years of the STOCK Act. The Senate gives 19% of the events, so its means have errors about twice the House's.
- **Survivorship.** Yahoo has no prices for 1,132 of the 4,008 traded tickers, which are mostly delisted. Losers are more often delisted, so the missing events likely bias both purchases and sales up. The comparison of purchases with sales is less affected than either mean.
- **The main null is not matched on size, and the matched null lacks NYSE breakpoints.** Table 1's null draws from every priced ticker, which includes many small and volatile stocks. That explains its wide ranges and positive means. The equal-chance and value-weighted matched nulls in Tables 3 and 4 fix this on the matched sample, leaving out about a quarter of the purchases (those with no CIK or no XBRL values, mostly ETFs, foreign filers and delisted companies). Even so, the matched cells come from the traded tickers with XBRL values rather than every listed stock, and size quintiles use all matched tickers rather than NYSE stocks alone as in Daniel et al. (1997), because no registered dataset gives each ticker's exchange as of each date.
- **The benchmark is SPY, not a factor model.** A tilt to large firms, to technology or to momentum would show in the abnormal return. A factor model would separate such tilts from stock choice.
- **The difference from sales ignores their overlap.** Purchases and sales share filing weeks, so the error of their difference treats them as independent and is approximate.
- **Bad prices.** The floor of USD 0.01 removes the worst of Yahoo's adjusted closes, but a bad close above the floor would stay. The floor was set after the first run on this sample.
- **The amounts are ranges.** The amount weight uses each range's midpoint. The open top range uses its lower end.
- **Parsing.** The trades come from parsed PDF and web reports. A scanned report gives no trades. The parser's error rate on the rows it reads was not measured.

## Conclusion

Buying the stocks that members of Congress disclosed, on the day after each filing, did not beat SPY from 2014 to 2026, after costs. None of nine trials, fixed in advance, rejects the null under Holm's correction, and all nine means are negative. The purchases did no better than the same members' sales, or than random tickers on the same days, and their best outcomes were smaller than random picks'. Against random tickers of the same size, book-to-market and momentum, drawn with equal chance or weighted by market value, the means and tails still show no edge. Senate purchases did better than House purchases in an exploratory split, but only when a few senators with many trades carry the mean. Moving entry back to the trade date (not tradable) still rejects zero of nine trials. Pooled equal- and member-weighted purchases trail SPY before filing and across every hold, and neither chamber beats SPY significantly from the trade date. Faster filings outperform late ones past 45 days, yet even prompt filings do not beat SPY. The result fits Belmont et al. (2022), who found no edge for purchases from the trade date. For both chambers from 2014 to 2026, the public filings gave an outside investor no edge to trade on.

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

The matched nulls (#1764, #1807) have their own run. It pulls each company's share count and stockholders' equity from the SEC's XBRL company facts into `congress-matched` in the pull cache, runs both equal-chance and value-weighted cell draws, and writes `matched.jsonl`. It needs `SEC_USER_AGENT`, a name and a contact for the SEC. Pass `--no-pull` to reuse cached Yahoo prices and XBRL facts without pulling again:

```bash
uv run python scripts/congress_matched_run.py --staging <staging>
```

The trade-date and filing-delay decay study (#1766) merges its `decay-*` rows into `results.jsonl`, keeping the main study's rows intact, and feeds Figure 3 (`media/decay.svg`). Pass `--no-pull` to read the existing cached Yahoo prices without pulling again:

```bash
uv run python scripts/congress_decay_run.py --staging <staging> --no-pull
uv run python scripts/paper_figures.py
```

The run pulls each ticker's prices into the local pull cache (`~/.cache/open-familyoffice/backtests/shared`), records the nine trials in a ledger beside it, and writes `results.jsonl`. The null's draws use the seed 976. Prices that Yahoo revises later can move the results slightly. The results here are from prices pulled on 2026-12-04.

### The models' part

An agent built on Claude Opus 5.5 proposed the design from the issue's plan and the four reviews, wrote the code and ran it, and wrote this paper. Another agent built on the same model ran it again on the full sample from 2014, found the bad prices and added the floor and the chamber split. An agent built on Gemini 4 Neon added the trade-date and filing-delay decay study (#1766), Figure 3, and the corresponding text. Another agent built on Gemini 4 Neon documented the six differences from Daniel et al. (1997) and added the value-weighted matched null robustness test (#1807). The maintainer chose to run the first pull of the data, and to pull it locally rather than on Modal.
