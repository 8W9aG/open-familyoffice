# Does Buying What Members of Congress Bought Beat the Market After the Filing?

Members of Congress must disclose their stock trades within 45 days, and anyone can follow those trades once the reports appear. We ask whether following them can work for an investor who only sees the public filing. We take 28,641 disclosed stock purchases and 29,433 sales filed by 359 members of both chambers from January 2014 to November 2026. We enter each at the close of the first trading day after its filing, and measure its return over SPY after costs. Nine trials, fixed before any price was read, cross three holds (20, 60 and 120 trading days) with three weights (equal, by amount and by member). No trial rejects the null under Holm's correction: the purchases' means range from −0.80% to −0.08%, and the smallest one-sided p-value is 0.58. Purchases do no better than the same members' sales, whether tested under a paired circular block bootstrap over filing weeks (smallest two-sided p = 0.43) or in calendar time, and no better than random tickers drawn on the same filing days. The purchases' best outcomes are also smaller than random tickers' at the 95th and 99th percentiles. Against random tickers of the same size, book-to-market and momentum, drawn with equal chance or in proportion to market value, the purchases still show no edge. Regressing daily calendar-time filing-date portfolios on the Fama–French five factors plus momentum with Newey–West HAC errors explains 72% to 97% of daily variance and rejects zero of nine trials (annualised net alphas −1.13% to +1.55%, smallest one-sided p = 0.24). Equal- and member-weighted purchases tilt toward small, value, weak-profitability and low-momentum stocks, whereas large-dollar purchases tilt toward growth. In an exploratory split, Senate purchases beat House purchases at 20 and 120 days over SPY. That gap rests on a few senators with many trades, loses significance at 120 days under a 24-week block bootstrap (p = 0.054), and vanishes under the factor model at every hold. Measuring from the trade date itself (not tradable, an upper bound) also rejects zero of nine trials. Equal- and member-weighted purchases trail SPY before filing (−0.25% and −1.02%) and at every hold, while amount-weighted purchases show only a noisy pre-filing gain (+0.54%, p = 0.024) that fades before disclosure. Post-filing returns fall with filing delay at 60 and 120 days, but that slope comes from late filings trailing SPY rather than prompt filings beating it. The result fits Belmont et al. (2022), who find no edge for purchases after the STOCK Act even at the trade date.

**Status:** Published 2026-12-08. Changes since are in the addenda at the end.

## Introduction

Since the STOCK Act of 2012, each member of Congress files a Periodic Transaction Report within 45 days of a stock trade by the member, a spouse or a dependent child. The reports are public, and a member's trades get wide attention when they precede news that moves the stock. Funds and apps now sell portfolios that follow the disclosed trades. The question for an investor is simple. Members may know more than the market, but the investor learns of each trade only when its report is filed, often weeks later. Does any edge survive that delay, and the costs of trading on it?

Earlier studies answer a different question. They measure returns from the trade date, which no outside investor could use, and most of them use data from before the STOCK Act. Their results also disagree, as the related work below shows. A test from the filing date, on recent data, with the design fixed in advance, is what an investor would need, and earlier work leaves it open.

This paper makes seven contributions:

- a test of disclosed purchases from the day after their filing, net of costs, on 2014 to 2026 data from both chambers.
- nine trials of hold and weight, fixed in code before any price was read, with Holm's correction across them.
- two comparisons beyond the market: the same members' sales (with a paired circular block bootstrap over filing weeks), and random tickers drawn on the same filing days.
- a comparison of the tails with random tickers, as Belmont et al. (2022) did from the trade date.
- an exploratory split of the House and the Senate.
- a trade-date and filing-delay decay diagnostic (not tradable, an upper bound) that separates no edge from an edge spent before disclosure.
- Fama–French five-factor plus momentum regressions with Newey–West HAC errors on daily calendar-time portfolios, separating factor tilts from stock selection.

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

**The comparisons.** The sales of the same trial are the first comparison. Because purchases and sales share filing weeks and multi-week holding windows, the error for their difference comes from a paired circular block bootstrap over contiguous ISO filing weeks (Politis & Romano, 1992), with 10,000 draws and seed 976 (#1765). Each draw resamples purchases and sales together in blocks matched to the holding window's calendar-week overlap (4, 12 and 24 weeks for 20-, 60- and 120-day holds). Politis and Romano's (1992) theorems cover the univariate sample mean, so pairing two weighted-ratio means is our extension. This replaces the original pre-registered independent-samples approximation, and we also compute 1-week paired blocks to separate same-week covariance from multi-week overlap. The second comparison is a null of random tickers. In each of 1,000 draws, each purchase's ticker is replaced by one drawn at random from the tickers with a return from the same entry day. The trial's p-value against the null is the share of draws with a mean at or above the purchases' mean. The draws use the seed 976. For each hold, the purchases' 95th and 99th percentiles are also compared with the draws'.

**Factor-model regressions.** Cross-sectional correlation among stocks sharing event dates inflates naive event-study rejection rates (Kolari & Pynnönen, 2010). To absorb that correlation and separate size, value, profitability, investment and momentum tilts from stock choice, we form daily calendar-time portfolios for each trial and side (#1765). Every disclosed trade enters at the close of the first trading day after its filing date and stays in the portfolio for $N$ trading days ($N \in \{20, 60, 120\}$), using the same USD 0.01 bad-price floor. For net returns, each trade's round-trip cost $c_i$ is amortised evenly as $c_i / N$ per active day. The equal weight gives each active trade 1, the amount weight uses its bracket midpoint, and the member weight gives each active member one share each day without look-ahead. We regress daily portfolio excess returns over the daily risk-free rate $R_{f,t}$ on the six daily factors from the Kenneth R. French Data Library (`french-library`, #330, [data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), rebuilt monthly with no versioned archive, copyright Eugene F. Fama and Kenneth R. French with no separate licence text, derived results published only):

$$
R_{p,t} - R_{f,t} = \alpha + \sum_{k=1}^{6} \beta_k f_{k,t} + \varepsilon_t
$$

where $f_{1,t}, \dots, f_{6,t}$ are the six daily factor returns (`Mkt-RF`, `SMB`, `HML`, `RMW`, `CMA` and `Mom`). For zero-cost long-short spreads ($R_{\mathrm{buy},t} - R_{\mathrm{sell},t}$ and House minus Senate), no risk-free rate is subtracted. Standard errors are heteroskedasticity and autocorrelation consistent (HAC) under Newey and West (1987) with Bartlett weights. The lag rule $L = \lfloor 4(T/100)^{2/9} \rfloor = 8$ trading days comes from later work rather than Newey and West (1987). Purchase and sale portfolios span $T = 3{,}202$ aligned trading days from 2014-01-07 to 2026-09-30, with 47 active days after the library's last published date. Purchases minus sales spans 3,200 shared days from 2014-01-09. Senate chamber portfolios span 2,911 days at 20 days and 2,950 days at 60 and 120 days from 2015-01-07. Daily alphas are reported annualised ($252\,\hat\alpha$). Both the factor regressions and the paired block bootstrap were added after the SPY results were known (#1765), so they are post-hoc robustness tests rather than pre-registered trials.

**The exploratory splits.** Purchases by the member alone are compared with purchases by a spouse, a joint account or a child, at 60 days with the equal weight. House purchases are compared with Senate purchases at each hold, with the equal weight, and each chamber's mean is also given with the member weight. These splits are not counted in Holm's correction. The committee split waits for a dataset of committees.

**Fixed in advance.** The trials, the measure, the costs, the null and its seed were posted on #976 and committed in `scripts/congress_buys.py` before any price was pulled. The first version of this paper ran them on reports from April 2018, nearly all from the House, because the earlier reports were not yet parsed. This version runs the same trials on the full sample from 2014 (#1386), so its results are a second look at the same design, not a new test. The paper reports every trial, and no trial was added or changed after a run. Two things changed after the data were seen. The first is the chamber split, which is exploratory. The second is the floor on bad prices. Before the floor, the sales' 120-day mean with the equal weight was +3.75%, with a standard error of 2.73, and the random tickers' mean at that hold was +18.9%. Three sales of one over-the-counter symbol, with returns of up to 45,500%, made most of the sales' mean, and bad prices among the random tickers made most of the null's. With the floor, the purchases' means moved by at most 0.24 percentage points, and no trial rejected under Holm's correction either way. The project's ledger records both runs. Figure 1 is animated because its argument is the order of the paths over time.

## Do purchases beat the market after the filing?

The question is whether the average disclosed purchase, bought the day after its filing, earns more than SPY after costs. Table 1 gives each trial. No trial comes near the 5% level: the smallest one-sided p-value is 0.58, for the amount weight at 20 days, and Holm's correction rejects none of the nine. All nine means are negative, from −0.08% at 20 days to −0.80% for the member weight at 120 days. So, on the full sample, the purchases trailed SPY after costs in every trial, although by less than their errors.

**Table 1.** Each trial's mean net return over SPY, in percent, with its clustered standard error in brackets. The p-values for purchases are one-sided, above zero. The difference from sales is two-sided. Its standard error and p-value come from a paired circular block bootstrap over filing weeks (10,000 draws, block length 4, 12 or 24 weeks). That bootstrap uses prices pulled on 2026-12-07, where Yahoo revisions shift 60-day differences by 0.03 to 0.07 percentage points and other holds by at most 0.01 points. The null's mean is that of 1,000 draws of random tickers on the same days, and its p-value is the share of draws at or above the purchases' mean.

| Hold (days) | Weight | Purchases, % | p | Sales, % | Difference, % | p | Null mean, % | p against null |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | equal | −0.08 (0.12) | 0.74 | −0.06 (0.17) | −0.02 (0.17) | 0.91 | +0.35 | 0.93 |
| 20 | amount | −0.08 (0.37) | 0.58 | −0.14 (0.41) | +0.06 (0.49) | 0.90 | +0.22 | 0.59 |
| 20 | member | −0.16 (0.32) | 0.70 | −0.04 (0.32) | −0.12 (0.47) | 0.80 | +0.40 | 0.66 |
| 60 | equal | −0.26 (0.21) | 0.89 | −0.16 (0.27) | −0.10 (0.41) | 0.76 | +0.57 | 0.96 |
| 60 | amount | −0.40 (0.60) | 0.75 | −0.54 (0.58) | +0.14 (0.73) | 0.92 | +0.45 | 0.67 |
| 60 | member | −0.69 (0.61) | 0.87 | −0.28 (0.51) | −0.41 (0.80) | 0.62 | +0.48 | 0.91 |
| 120 | equal | −0.58 (0.32) | 0.97 | −0.36 (0.38) | −0.22 (0.50) | 0.66 | +1.39 | 1.00 |
| 120 | amount | −0.32 (0.81) | 0.65 | +0.45 (1.20) | −0.77 (1.13) | 0.49 | +1.59 | 0.70 |
| 120 | member | −0.80 (0.88) | 0.82 | +0.33 (0.98) | −1.13 (1.44) | 0.43 | +0.83 | 0.87 |

Figure 1 shows how the gap builds up, before costs and with the equal weight. Purchases stay within 0.15 percentage points of SPY for the first 60 days, with a peak of +0.14% at day 24, and fall below zero from day 48. They then drift down to −0.45% at 120 days. That drift is small against the trades' noise, and only the equal weight at 120 days has an interval that nearly excludes zero, on the side below it.

**Figure 1.** The mean return over SPY, before costs, of purchases and sales from the day after the filing. Both paths stay within about half a percentage point of zero.

![Two lines over 120 trading days after the filing, for purchases and for sales. Both stay within about half a percentage point of zero, below it at the end.](media/path.svg)

## Do purchases beat the same members' sales?

If members knew which stocks would rise, their purchases should beat their sales, whatever the market did. Table 1's difference column tests that with the paired circular block bootstrap over filing weeks. No difference is significant: the smallest two-sided p-value is 0.43 for the 120-day member weight (centred bootstrap p = 0.44), compared with 0.39 under the earlier independent-samples approximation. In seven of the nine trials the purchases did worse than the sales, by up to 1.13 percentage points for the member weight at 120 days. Figure 1 shows the same with the equal weight: the two paths stay together for 60 days, and the sales end higher, at −0.22% against −0.45%.

Separating the two overlap effects shows why the paired bootstrap matters. Because buys and sells share filing weeks, their bootstrap means correlate positively in every trial (+0.11 to +0.80). Resampling single weeks together (1-week blocks) narrows the difference's standard error below the independent-samples approximation in all nine trials. For instance, it drops from 0.21% to 0.16% at 20 days equal weight, and from 0.50% to 0.40% at 120 days equal weight. Preserving consecutive multi-week holding overlap (4-, 12- and 24-week blocks) offsets part or all of that reduction. The horizon-matched error is narrower than independent-samples in four trials (20-day equal, 20-day amount, 60-day amount and 120-day amount). It is wider in five, such as 0.41% against 0.35% at 60 days equal weight, against 1.13% versus 1.45% at 120 days amount weight. Under every block length, purchases and sales earn the same up to noise, which is what the absence of information predicts.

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

This split is exploratory, and is not counted in Holm's correction. At 60 days with the equal weight, the members' own 11,125 priced purchases trailed SPY by 0.43% (standard error 0.32). The 12,998 purchases by a spouse, a joint account or a child trailed it by 0.11% (0.25). The difference of −0.33 percentage points has a two-sided p-value of 0.42 under the independent-samples error, and 0.48 (standard error 0.45) under the paired 12-week circular block bootstrap over filing weeks. So the data show no sign that trades in a family member's name carry more information than the member's own.

## Do Senate purchases differ from House purchases?

The two chambers could differ, because senators sit on fewer, broader committees and the earlier studies of each chamber found different edges (Ziobrowski et al., 2004, 2011). This split is exploratory: it was planned only after the first version's results were known, and it is not counted in Holm's correction. Table 5 gives each chamber's purchases at each hold.

**Table 5.** Each chamber's purchases, with their mean net return over SPY in percent and its clustered standard error in brackets. The equal weight is the split's measure, and the difference is two-sided. The member weight gives each member's purchases one share in total.

| Hold (days) | House purchases | House, equal, % | Senate purchases | Senate, equal, % | Difference, % | p | House, member, % | Senate, member, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | 19,890 | −0.20 (0.13) | 4,406 | +0.47 (0.24) | −0.67 | 0.014 | −0.25 (0.35) | +0.31 (0.60) |
| 60 | 19,733 | −0.34 (0.24) | 4,390 | +0.10 (0.41) | −0.43 | 0.36 | −0.82 (0.68) | +0.04 (1.15) |
| 120 | 19,446 | −0.88 (0.34) | 4,015 | +0.86 (0.65) | −1.74 | 0.017 | −0.85 (0.99) | −0.55 (1.71) |

With the equal weight, Senate purchases beat House purchases at 20 days, by 0.67 percentage points (p = 0.014), and at 120 days, by 1.74 points (p = 0.017). At 60 days the gap is smaller and not significant. The Senate's own mean is +0.47% at 20 days, with a one-sided p-value of 0.025, and +0.86% at 120 days, with one of 0.09. The House's purchases trail SPY in each hold.

The member weight shows where the Senate's gap comes from. About 4,400 Senate purchases come from 38 senators, and one of them filed 22% of them. When each senator counts once, the Senate's mean falls to +0.31% at 20 days and to −0.55% at 120 days, and neither is far from zero. Allowing for shared filing weeks and holding overlap with the paired circular block bootstrap also weakens the 120-day equal-weighted gap. Its 24-week block standard error widens from 0.73% to 0.90%, pushing the two-sided p-value to 0.054 (centred bootstrap p = 0.056). The 20-day gap remains near 0.01 (4-week block standard error 0.26%, p = 0.009), and 60 days remains non-significant (12-week standard error 0.52%, p = 0.43). So the equal-weight gap rests on a few senators who trade often, not on senators as a group. A split that was chosen after the data, with three holds, a p-value near 0.015 and a mean carried by a few members, suggests where to look next. It does not show that following the Senate's filings would beat the market.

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

## Do factor tilts explain the filing-date returns?

Benchmarking against SPY alone mixes stock selection with exposure to size, value, profitability, investment and momentum. To separate those tilts from stock choice, Table 8 regresses daily calendar-time filing-date portfolio excess returns on the Fama–French five factors plus momentum. Standard errors follow Newey and West (1987) with 8 lags across 3,202 trading days from 2014-01-07 to 2026-09-30. Across all nine hold-by-weight trials, zero reject the null under Holm's correction, and none reaches the 5% level even before correction. Annualised net alphas for purchases range from −1.13% (20-day equal weight, $t = -0.82$, one-sided p = 0.79) to +1.55% (60-day amount weight, $t = +0.65$, p = 0.26) and +1.38% (120-day amount weight, $t = +0.71$, p = 0.24). Even before costs, gross purchase alphas fail to reach significance in every trial (annualised +0.16% to +2.13%, smallest one-sided p = 0.13 for 20-day member weight). Zero-cost long-short portfolios of purchases minus sales likewise show no significant alpha in any trial: annualised net alphas run from −1.90% (120-day member weight, two-sided p = 0.12) to +3.61% (60-day amount weight, p = 0.20).

**Table 8.** Fama–French five-factor plus momentum regressions of daily calendar-time filing-date portfolios, net of amortised costs (2014-01-07 to 2026-09-30, 3,202 days for purchases and 3,200 shared days for buys minus sells, Newey–West HAC errors with 8 lags). Annualised purchase alpha is $252\,\hat\alpha$ in percent with its HAC standard error in brackets and one-sided p-value above zero. Factor loadings and $R^2$ are for purchases. The last two columns give the annualised net alpha and two-sided p-value of the zero-cost purchases-minus-sales portfolio.

| Hold | Weight | Alpha, %/yr | p | $R^2$ | Mkt-RF | SMB | HML | RMW | CMA | Mom | Buys − Sells, %/yr | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | equal | −1.13 (1.38) | 0.79 | 0.93 | +0.96 | +0.11 | +0.09 | −0.06 | +0.08 | −0.07 | +1.35 (1.98) | 0.50 |
| 20 | amount | −0.43 (3.10) | 0.55 | 0.72 | +1.01 | +0.03 | −0.06 | −0.13 | +0.15 | −0.07 | +1.71 (3.88) | 0.66 |
| 20 | member | +0.09 (1.66) | 0.48 | 0.90 | +0.95 | +0.13 | +0.07 | −0.06 | +0.06 | −0.06 | +2.00 (2.27) | 0.38 |
| 60 | equal | −0.01 (0.96) | 0.51 | 0.96 | +0.96 | +0.12 | +0.09 | −0.05 | +0.06 | −0.06 | +0.37 (1.16) | 0.75 |
| 60 | amount | +1.55 (2.38) | 0.26 | 0.82 | +1.02 | +0.03 | −0.13 | −0.11 | +0.16 | −0.05 | +3.61 (2.82) | 0.20 |
| 60 | member | −0.43 (1.23) | 0.64 | 0.94 | +0.96 | +0.11 | +0.07 | −0.08 | +0.05 | −0.06 | −1.45 (1.42) | 0.31 |
| 120 | equal | +0.01 (0.86) | 0.50 | 0.97 | +0.96 | +0.12 | +0.09 | −0.05 | +0.05 | −0.08 | +0.22 (0.80) | 0.78 |
| 120 | amount | +1.38 (1.94) | 0.24 | 0.88 | +1.06 | −0.01 | −0.11 | −0.11 | +0.13 | −0.05 | +1.30 (2.10) | 0.53 |
| 120 | member | +0.09 (0.99) | 0.46 | 0.96 | +0.96 | +0.10 | +0.06 | −0.10 | +0.04 | −0.08 | −1.90 (1.24) | 0.12 |

The six factors explain 72% to 97% of daily return variance and uncover clear, stable style tilts (Figure 4). Equal- and member-weighted purchases carry market betas slightly below one (0.95 to 0.96) and positive size loadings (SMB +0.10 to +0.13, $t = +5.9$ to $+10.1$). They also load positively on value (HML +0.06 to +0.09, $t = +4.1$ to $+7.6$) and conservative investment (CMA +0.04 to +0.08). Their profitability loadings are negative (RMW −0.05 to −0.10, $t = -3.6$ to $-7.5$), and their momentum loadings are negative as well (Mom −0.06 to −0.08, $t = -5.7$ to $-10.5$). That factor profile mirrors Eggers and Hainmueller (2013), who also found positive SMB and HML and negative momentum in 2004–2008 portfolios, and contrasts with the small-growth tilt in Ziobrowski et al.'s (2004) 1993–1998 tables. By contrast, weighting by dollar amount removes the small-cap tilt (SMB −0.01 to +0.03, $|t| \le 1.1$) and raises market beta to 1.01–1.06. It also flips value strongly into growth (HML −0.13 at 60 days, $t = -3.8$, and −0.11 at 120 days, $t = -4.5$).

These tilts explain why equal- and member-weighted purchases trailed SPY in Table 1 yet show near-zero factor alphas in Table 8. Over 2014 to 2026, SPY loaded on large-cap, profitable stocks (Mkt-RF +0.99, SMB −0.11, RMW +0.05), the opposite side of members' equal-weighted trades. Controlling for those exposures removes the drag against SPY, leaving annualised net alphas at −0.01% (60-day equal) and +0.01% (120-day equal), but reveals no stock-picking alpha.

**Figure 4.** Left: annualised net FF5 + momentum alphas for purchases and purchases minus sales across the nine trials, with 95% Newey–West confidence intervals. Right: style factor loadings for 60-day equal- and amount-weighted purchases.

![Two-panel horizontal interval chart. Left shows annualised net FF5 plus momentum alphas for purchases and purchases minus sales across nine trials, all crossing zero. Right shows SMB, HML, RMW, CMA and Mom loadings for 60-day equal- and amount-weighted purchases.](media/factors.svg)

Fitting the same factor model to the exploratory chamber split reinforces Table 5's caution. Neither House nor Senate purchases earn significant FF5 + momentum alpha at any hold or weight. House equal-weighted net alphas are −2.18%, −0.42% and −0.50% a year (one-sided p = 0.93, 0.66 and 0.70). Senate equal-weighted net alphas are +3.45%, +0.57% and +1.91% a year (p = 0.18, 0.40 and 0.13), and member-weighted Senate alphas have p = 0.08 to 0.37. Moreover, the House-minus-Senate spread that appeared nominally significant against SPY at 20 and 120 days loses significance at every hold after factor adjustment. Equal-weighted two-sided p-values are 0.17 at 20 days, 0.72 at 60 days and 0.16 at 120 days, and member-weighted p-values run from 0.15 to 0.65. Equal-weighted Senate purchases carry a slightly higher market beta than House purchases (0.99 to 1.00 against 0.95 to 0.96, Mkt-RF spread $t = -2.1$ to $-4.2$). Market exposure therefore accounts for part of their raw edge over SPY during a rising market.

## Discussion

The nine trials, the two comparisons, the tails and the factor regressions agree. An investor who bought what members of Congress disclosed, on the day after each filing, would not have beaten SPY or a six-factor benchmark from 2014 to 2026. The purchases did no better than the same members' sales under either a paired filing-week block bootstrap or calendar-time factor regressions, and no better than random or characteristic-matched tickers on the same days. The first version of this paper, on reports from 2018 on, nearly all from the House, found the same. Its one hint, positive means with the amount weight, did not survive the longer sample, where all nine SPY-relative means are negative and no FF5 + momentum alpha reaches significance.

Three explanations fit a null at the filing date. The first is that members have no edge, as Belmont et al. (2022) find from the trade date, and Eggers and Hainmueller (2013) find in members' whole portfolios. The second is that any edge is spent by the time the report is filed, a median of 27 days later. The trade-date and decay tests in Table 6 and Figure 3 separate these two: equal-weighted and member-weighted purchases trail SPY before filing and across all holds from the trade date itself, which favours the first explanation over the second. Only amount-weighted purchases show a positive, noisy pre-filing gain (+0.54%, fading toward zero by halfway to filing), and none of the nine trade-date trials rejects under Holm's correction. Likewise, although post-filing returns decline with reporting delay in Table 7, the slope reflects underperformance of late filings rather than positive alpha in prompt ones. The factor regressions in Table 8 add a sharp clarification: equal- and member-weighted purchases trailed SPY mainly because they tilted toward smaller, value, lower-profitability and contrarian stocks, yet removing those tilts leaves zero alpha rather than positive skill. The third explanation is that an edge exists in a part of the sample that the averages hide, such as one chamber, a few members or a committee's industries. The owner split found nothing. The chamber split found Senate purchases ahead of House purchases after filing over SPY. However, the member weight places that gap on a few senators, and a 24-week paired block bootstrap pushes the 120-day gap above 5% (p = 0.054). In addition, FF5 + momentum adjustment removes the chamber gap at every hold, and neither chamber beats SPY from the trade date. The committee split waits for a dataset of committees.

The result also bears on the products that sell copies of members' trades. A back-test that dates each trade at its execution measures returns that no outside investor could capture. This paper tests both dates on 2014 to 2026 data over 20 to 120 trading days: neither the tradable filing-date copy nor untradable trade-date entry beats SPY significantly in either chamber. Eggers and Hainmueller (2013) already found that Ziobrowski et al.'s (2004, 2011) trade-date edge had vanished in 2004–2008 before the STOCK Act, and our 2014–2026 trade-date results align with Belmont et al. (2022) after it.

## Limitations

- **The sample starts in 2014, and is mostly the House.** No trades come from reports filed in 2012 or 2013, the first two years of the STOCK Act. The Senate gives 19% of the events, so its means have errors about twice the House's.
- **Survivorship.** Yahoo has no prices for 1,132 of the 4,008 traded tickers, which are mostly delisted. Losers are more often delisted, so the missing events likely bias both purchases and sales up. The comparison of purchases with sales is less affected than either mean.
- **The main null is not matched on size, and the matched null lacks NYSE breakpoints.** Table 1's null draws from every priced ticker, which includes many small and volatile stocks. That explains its wide ranges and positive means. The equal-chance and value-weighted matched nulls in Tables 3 and 4 fix this on the matched sample, leaving out about a quarter of the purchases (those with no CIK or no XBRL values, mostly ETFs, foreign filers and delisted companies). Even so, the matched cells come from the traded tickers with XBRL values rather than every listed stock, and size quintiles use all matched tickers rather than NYSE stocks alone as in Daniel et al. (1997), because no registered dataset gives each ticker's exchange as of each date.
- **Factor-model sample cutoff and calendar-time weighting.** The daily factors from the Kenneth R. French Data Library end on 2026-09-30, leaving out 47 late-2026 trading days from Table 8. Calendar-time portfolios also weight each active trading day equally rather than each trade equally, so busy filing periods receive less relative weight than in Table 1.
- **Block-length choice in the paired bootstrap.** Table 1's paired circular block bootstrap fixes the block length to each hold's calendar-week overlap (4, 12 and 24 weeks) rather than calibrating a data-driven length or using random geometric blocks (Politis & Romano, 1994). One-week paired blocks give the same null across all nine trials.
- **Bad prices.** The floor of USD 0.01 removes the worst of Yahoo's adjusted closes, but a bad close above the floor would stay. The floor was set after the first run on this sample.
- **The amounts are ranges.** The amount weight uses each range's midpoint. The open top range uses its lower end.
- **Parsing.** The trades come from parsed PDF and web reports. A scanned report gives no trades. The parser's error rate on the rows it reads was not measured.

## Conclusion

Buying the stocks that members of Congress disclosed, on the day after each filing, did not beat SPY or a six-factor model from 2014 to 2026, after costs. None of nine trials, fixed in advance, rejects the null under Holm's correction, and all nine SPY-relative means are negative. The purchases did no better than the same members' sales under a paired filing-week block bootstrap (smallest two-sided p = 0.43), or than random tickers on the same days, and their best outcomes were smaller than random picks'. Against random tickers of the same size, book-to-market and momentum, drawn with equal chance or weighted by market value, the means and tails still show no edge. Regressing daily calendar-time portfolios on the Fama–French five factors plus momentum with Newey–West HAC errors explains 72% to 97% of daily variance. It rejects zero of nine trials (smallest one-sided p = 0.24), showing that factor tilts account for the SPY drag without leaving positive stock-selection alpha. Senate purchases did better than House purchases in an exploratory split over SPY, but only when a few senators with many trades carry the mean, and the difference vanishes under the factor model. Moving entry back to the trade date (not tradable) still rejects zero of nine trials. Pooled equal- and member-weighted purchases trail SPY before filing and across every hold, and neither chamber beats SPY significantly from the trade date. Faster filings outperform late ones past 45 days, yet even prompt filings do not beat SPY. The result fits Belmont et al. (2022), who found no edge for purchases from the trade date. For both chambers from 2014 to 2026, the public filings gave an outside investor no edge to trade on.

## References

- Belmont, W., Sacerdote, B., Sehgal, R., & Van Hoek, I. (2022). *Do senators and house members beat the stock market? Evidence from the STOCK Act*. Journal of Public Economics, 207, 104602. [doi.org/10.1016/j.jpubeco.2022.104602](https://doi.org/10.1016/j.jpubeco.2022.104602).
- Daniel, K., Grinblatt, M., Titman, S., & Wermers, R. (1997). *Measuring mutual fund performance with characteristic-based benchmarks*. The Journal of Finance, 52(3), 1035–1058. [doi.org/10.1111/j.1540-6261.1997.tb02724.x](https://doi.org/10.1111/j.1540-6261.1997.tb02724.x).
- Eggers, A. C., & Hainmueller, J. (2013). *Capitol losses: The mediocre performance of congressional stock portfolios*. The Journal of Politics, 75(2), 535–551. [doi.org/10.1017/S0022381613000194](https://doi.org/10.1017/S0022381613000194).
- Kolari, J. W., & Pynnönen, S. (2010). *Event study testing with cross-sectional correlation of abnormal returns*. The Review of Financial Studies, 23(11), 3996–4025. [doi.org/10.1093/rfs/hhq072](https://doi.org/10.1093/rfs/hhq072).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Politis, D. N., & Romano, J. P. (1994). *The stationary bootstrap*. Journal of the American Statistical Association, 89(428), 1303–1313. [doi.org/10.1080/01621459.1994.10476870](https://doi.org/10.1080/01621459.1994.10476870).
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

The factor-model regressions and paired filing-week circular block bootstrap (#1765) pull the daily Kenneth French factors (`ff5.Mkt-RF`, `ff5.SMB`, `ff5.HML`, `ff5.RMW`, `ff5.CMA`, `ff5.RF` and `mom.Mom`) via `french-library` (#330), merge their `factor-*` and `overlap-*` rows into `results.jsonl`, and feed Figure 4 (`media/factors.svg`). The block bootstrap uses 10,000 draws and seed 976:

```bash
uv run python scripts/congress_factors_run.py --staging <staging> --no-pull
uv run python scripts/paper_figures.py
```

The run pulls each ticker's prices into the local pull cache (`~/.cache/open-familyoffice/backtests/shared`), records the nine trials in a ledger beside it, and writes `results.jsonl`. The null's draws use the seed 976. Prices that Yahoo revises later can move the results slightly. The main SPY and decay results come from prices pulled on 2026-12-04. The factor-model and paired block-bootstrap rows come from prices pulled on 2026-12-07 and French factors through 2026-09-30.

### The models' part

An agent built on Claude Opus 5.5 proposed the design from the issue's plan and the four reviews, wrote the code and ran it, and wrote this paper. Another agent built on the same model ran it again on the full sample from 2014, found the bad prices and added the floor and the chamber split. An agent built on Gemini 4 Neon added the trade-date and filing-delay decay study (#1766), Figure 3, and the corresponding text. Another agent built on Gemini 4 Neon documented the six differences from Daniel et al. (1997) and added the value-weighted matched null robustness test (#1807). Another agent built on Gemini 4 Neon added the Fama–French five-factor plus momentum regressions, the paired filing-week circular block bootstrap, Figure 4, and the corresponding text (#1765). The maintainer chose to run the first pull of the data, and to pull it locally rather than on Modal.

## Addenda

### 2026-12-11

**The matched nulls leave out share counts below one million (#2532, #2577).** The size of a ticker in Tables 3 and 4 is its close times its latest share count in the SEC's XBRL company facts. Some filers tag that count in thousands or millions, or put 0, 100 or 1,000 on the cover page. Such a ticker got a market value a thousandth or a millionth of the true one, so it went in the smallest size quintile. Since #2532, `sec-xbrl` and each read of a store leave out a count below one million shares. The latest count above that stands in. A ticker whose only count was 0 had no cell before, so the fix adds purchases to the matched sample. It removes none.

We reran `scripts/congress_matched_run.py --no-pull` on 2026-12-11, on the same trades and the same XBRL facts. The sample line does not change: 2,876 priced tickers, 2,034 of them with a CIK. The prices are the ones cached on 2026-12-11. Other runs have updated that cache since the published run, so the priced purchases are now 24,288, 24,168 and 23,457, not 24,296, 24,127 and 23,466. To separate the two changes, we also ran the script on the same cache with the filter turned off. The filter alone adds 36, 36 and 36 matched purchases. It moves the amount-weighted nulls most: at 120 days, the equal-chance matched null's mean goes from −0.40% to +0.57%, and the value-weighted one from −0.83% to +0.48%. At 60 days, the value-weighted mean goes from −0.42% to −0.11%. The other nulls' means move by 0.1 points or less. The two tables below give the December rerun. Tables 3 and 4 and the text above give the published run.

**Table 3, rerun.** The columns are those of Table 3.

| Hold (days) | Weight | Purchases | Mean, % | Unmatched null, % | p | Matched null, % | p | Value-weighted null, % | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | equal | 18,048 | +0.03 (0.14) | +0.30 | 0.58 | +0.18 | 0.70 | +0.08 | 0.72 |
| 20 | amount | 18,048 | −0.09 (0.46) | +0.26 | 0.58 | −0.06 | 0.44 | +0.37 | 0.69 |
| 20 | member | 18,048 | +0.21 (0.32) | +0.20 | 0.24 | +0.09 | 0.28 | +0.10 | 0.28 |
| 60 | equal | 17,962 | −0.05 (0.23) | +0.55 | 0.67 | +0.01 | 0.21 | −0.05 | 0.45 |
| 60 | amount | 17,962 | −0.66 (0.76) | +0.57 | 0.71 | −0.03 | 0.65 | −0.11 | 0.71 |
| 60 | member | 17,962 | +0.47 (0.62) | +0.31 | 0.25 | +0.39 | 0.37 | +0.51 | 0.52 |
| 120 | equal | 17,404 | −0.12 (0.35) | +1.33 | 0.98 | +0.13 | 0.47 | −0.02 | 0.61 |
| 120 | amount | 17,404 | −0.39 (1.06) | +1.58 | 0.66 | +0.57 | 0.72 | +0.48 | 0.73 |
| 120 | member | 17,404 | +0.90 (0.91) | +0.91 | 0.33 | +0.80 | 0.41 | +0.85 | 0.45 |

**Table 4, rerun.** The columns are those of Table 4.

| Hold (days) | 95th, purchases | 95th, unmatched | 95th, matched | p | 95th, value-weighted | p | 99th, purchases | 99th, unmatched | 99th, matched | p | 99th, value-weighted | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | 13.6% | 15.7% | 14.0% | 0.99 | 13.7% | 0.88 | 27.3% | 34.4% | 28.2% | 0.94 | 27.9% | 0.85 |
| 60 | 24.3% | 27.8% | 24.4% | 0.52 | 24.3% | 0.43 | 48.0% | 64.4% | 51.1% | 0.99 | 49.1% | 0.83 |
| 120 | 35.5% | 42.6% | 36.2% | 0.90 | 35.4% | 0.44 | 74.2% | 106.5% | 80.8% | 1.00 | 78.8% | 0.96 |

| | Published run | Rerun |
| --- | --- | --- |
| Equal-chance matched null's means | −0.58% to +0.80% | −0.06% to +0.80% |
| Value-weighted null's means | −0.91% to +0.85% | −0.11% to +0.85% |
| Smallest p, equal-chance matched null | 0.24 | 0.21 |
| p range, value-weighted null | 0.24 to 0.68 | 0.28 to 0.73 |
| 99th percentile below the matched null, 60 and 120 days | 3.5, 6.9 points | 3.1, 6.5 points |
| 99th percentile below the value-weighted null, 60 and 120 days | 1.3, 5.0 points | 1.1, 4.6 points |
| Smallest tail p, value-weighted null | 0.40 | 0.43 |

**No conclusion changes.** Against either matched null, no trial's purchases come near the 5% level before any correction, and their right tail never exceeds the null's. The amount-weighted nulls at 60 and 120 days are now near or above zero, so the purchases' negative amount-weighted means now sit below them, at p = 0.65 to 0.73.

### 2027-01-01

**Share counts by class (#5090).** We repeated the matched study on the same 58,074 trades. The price cache now covers 2,602 tickers, down from 2,876 in December. Of these, 1,896 have a CIK. To isolate the effect of the share counts, we ran both versions on the same prices, equity figures and filing dates.

We found 22 tickers whose company-wide series had no count dated in 2026 by the November 29 filing cutoff and whose filings report shares by class. We used the registry's choice of classes, including its spin-off entries by CIK. We added classes only where they have equal claims. We kept the filing dates and the date ranges of successive issuers. We found a count dated in September, October or November 2026 for 21 tickers.

- Eight had no count at all. They were DELL, GOOG, GOOGL, META, NWS, NWSA, PLTR and VSNT.
- Thirteen had an old count. They were ACN, BLK, BRK-B, CHTR, CMCSA, F, IBKR, MA, NKE, REGN, SPG, UPS and V.
- BRK-A still had only an old count in this run. The one-million-share floor left its last Class A count in April 2010 (see #5154 below). We did not assume that every other gap in company facts came from share classes.

| Hold (days) | Purchases matched before | After | Added | Equal-weight mean over SPY before | After |
| --- | --- | --- | --- | --- | --- |
| 20 | 18,026 | 18,433 | 407 | 0.04% | 0.08% |
| 60 | 17,877 | 18,277 | 400 | −0.04% | 0.06% |
| 120 | 17,360 | 17,741 | 381 | −0.07% | 0.15% |

**The mean returns still show no significant advantage.** Across the nine trials, the smallest one-sided p-value for a mean was 0.151 against the equal-chance matched null and 0.108 against the value-weighted matched null.

One tail comparison now crosses 5% before correction. At 60 days the purchases' 95th percentile rose from 24.33% to 24.85% over SPY. The equal-chance matched null rose from 24.08% to 24.18% (p fell from 0.234 to 0.044). The value-weighted null gives 24.33% (p = 0.056). This was the only p-value below 0.05 across two percentiles, three holds and two matched nulls. It does not pass a Holm correction across those 12 comparisons.

**Berkshire Class A (#5154).** Berkshire reported 1,001,313 Class A shares on April 30, 2010. Its [next cover](https://www.sec.gov/Archives/edgar/data/1067983/000115752310004882/brka-20100630.xml) reported 976,414 on July 30. The one-million-share floor dropped that count and the next 65. The [October 28, 2026 count](https://www.sec.gov/Archives/edgar/data/1067983/000119312526452412/brka-20260930_htm.xml) was 480,476. Berkshire filed it on November 9. The study used it from November 10.

We lowered the floor to 100,000 shares only for Berkshire's Class A cover count. That keeps all 69 observations and still excludes any of these counts expressed in thousands. We repeated the comparison with both floors on the same trades, prices and filings. `matched.jsonl` gives the run with all 69 counts.

**Only the value-weighted comparison changed between the two runs.** The purchase counts, returns and equal-chance comparisons stayed the same. The smallest p-value for a mean against the value-weighted null rose from 0.108 to 0.113. At 60 days the p-value for the 95th percentile rose from 0.056 to 0.060 against that null. It stayed at 0.044 against the equal-chance null. The conclusion holds. Small changes in the unmatched results since #5090 also appear in the new run with the old floor.
