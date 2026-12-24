# Three Bond Event Sleeves Under Shrunk Minimum Variance: A "Paper Trade" Verdict on a Knife-Edge

A bond portfolio holds three sleeves that the repository's evaluator rejects one by one. One sleeve holds long-term Treasuries around Federal Reserve meetings, one trades them around Treasury auctions, and one holds high-yield bonds while banks ease their lending standards. Each hourly bar, the portfolio weights the sleeves by long-only minimum variance on a shrunk covariance of their last 140 bar returns. From January 1980 to December 2026, net of costs and before tax, it earned 5.08% a year with 3.57% volatility, a Sharpe ratio over bills of 0.26 and a maximum drawdown of 20.5%. Buy and hold of the two bond funds earned 5.74% a year with a Sharpe ratio of 0.25 and a drawdown of 28.7%. The evaluator's verdict is "paper trade", because the portfolio's Sharpe ratio per bar beats the benchmark's by 0.000120, and its deflated Sharpe ratio is 0.962 over one trial. We ask how much of that verdict survives a closer test. Little of it does. The verdict changed from "rejected" only when a fix to the backtest let the quarterly credit sleeve decide at its own horizon. On monthly returns, the portfolio's Sharpe ratio is 0.21, below buy and hold's 0.23, and 56% of paired bootstrap draws put it at or below buy and hold. Over the family's two trials, the deflated Sharpe ratio falls to 0.901 per bar and 0.867 daily, below the level of 0.95. The family's other trial, which holds the same sleeves in equal thirds, beats this portfolio over the full record and on every span from 2002. Over the full record, from 2002 and from 2014, 99% or more of the bootstrap draws put equal thirds ahead. Minimum variance gives a sleeve that holds risk alone the whole book, and it favours the high-yield mutual fund, whose stale daily price smooths its returns. A paper trade at the monthly Sharpe ratio would need 138 years to establish it.

**Status:** Preprint. Work left: #1084 (review of Hillenbrand 2025), #1628 (review of Lown and Morgan 2006), #1810 (review of Fleming et al. 2026), #1554 (portfolio family trial count), #1919 (credit and term factors).

## Note of 22 December 2026

Protocol version 15 (#3492) charges square-root price impact (`Y = 0.5`) on each price fill. On the rerun at the record's time, the portfolio's Sharpe ratio over bills falls from 0.259 to 0.063, and its deflated Sharpe ratio falls from 0.962 to 0.666. So its verdict changes from *candidate* to *rejected*.

## Note of 20 December 2026

From protocol version 14 (#3583), the check "excess after costs and tax" tests the gap of the Sharpe ratios on returns compounded by calendar month. It passes only when a one-sided test finds the gap above 0 at the 10% level. Before, any gap per period above 0 passed. On the rerun at the record's time, the portfolio's monthly Sharpe ratio over the bills, after costs and tax, trails its benchmark's by 0.007, with a one-sided p-value of 0.56 over 564 months. So its verdict is now *candidate*. Its other checks still pass. The text below gives the record of the earlier protocol.

## Introduction

Minimum-variance weighting is a standard answer to the estimation error of mean-variance optimisation, because it needs no forecast of mean returns. Kritzman et al. (2010, [review](../../docs/literature/fallacy-of-1-over-n.md)) argue that it beats naive $1/N$ weights out of sample, while DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) find that $1/N$ is rarely beaten. Ledoit and Wolf (2004, [review](../../docs/literature/honey-shrunk-covariance.md)) shrink the sample covariance matrix toward a constant-correlation target, so that an optimiser bets less on its noisiest entries. Each of these studies holds assets that are always invested. The question that they leave open is how a covariance-based weighting behaves when each sleeve holds risk only part of the time, and sits in Treasury bills otherwise.

This paper evaluates one recorded portfolio of this repository, `bonds-hourly-events-credit-minvar`, whose page is [portfolios/bonds-hourly-events-credit-minvar.html](https://open-familyoffice.com/portfolios/bonds-hourly-events-credit-minvar.html). Its three sleeves are event and regime rules on two bond funds. Its recorded backtest of 16 December 2026 has the verdict "paper trade", which lets a unit run forward on live data with no money at risk. By the project's rule (#1846), each unit with that verdict gets a paper that states its claim, its sources, its test, its results, what could make it fail, and what its paper trade must show.

The verdict is recent. The portfolio's first record was "rejected". On 19 December 2026 (#3552), the backtest changed so that each member of a portfolio decides only at its own horizon, as it does in its own run. Before that change, the quarterly credit sleeve decided at every hourly bar of the portfolio. On the rerun, the Sharpe ratio over bills rose from 0.23 to 0.26, and the verdict became "paper trade". The family's second trial, `bonds-hourly-events-credit-equal`, holds the same sleeves in equal thirds. Its own paper, [Treasuries on Fed and Auction Days, and High Yield While Banks Ease](../bonds-hourly-events-credit-equal/README.md), finds that its lead over buy and hold does not survive tests at matched risk. The central question of this paper is how much of the minimum-variance portfolio's verdict survives the same tests.

Our contributions are:

- A decomposition of the verdict's change under #3552. The members' own returns did not change. The change came from how the old backtest read the quarterly credit sleeve inside the portfolio, and we date its effect by year.
- A test of the verdict's margins: by sampling frequency, by span, by a paired block bootstrap, at matched risk, and over the family's two trials for the deflated Sharpe ratio.
- A direct comparison with the family's equal-weight trial, and a measurement of the weights that minimum variance gives each pattern of active sleeves.
- An account of what could make the portfolio fail, and of how long a paper trade must run to establish it.

This paper bears on question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the units with the verdict "paper trade" show, and how far each result can be trusted.

## Related work

The portfolio rests on three empirical claims about bond markets and on three papers about portfolio construction. We state each source within the limits of what we read.

For the Federal Reserve sleeve, Hillenbrand (2025) studies long-term US Treasury yields around meetings of the Federal Open Market Committee (FOMC). We read only the published abstract, because the article is behind a paywall, and its full review remains open as #1084. The abstract states that "a narrow window around Fed meetings captures the entire secular decline in U.S. Treasury yields". Holding a long-bond exchange-traded fund (`TLT`) for a 48-hour window around each statement is this repository's step, not a test that the abstract reports.

For the auction sleeve, Fleming et al. (2026) study intraday price pressure around US Treasury auctions with 33 years of interdealer data. We read the abstract and the Staff Report summary, and the full review remains open as #1810. The abstract reports that "yields rise in the hours before auction and reverse afterward". It adds that price pressure "has not increased in recent years, partly because non-dealer participants now absorb more auction supply". The sleeve trades an off-the-run long-bond fund on hourly bars, whereas the source studies on-the-run cash securities.

For the credit sleeve, Lown and Morgan (2006) model bank lending standards from the Federal Reserve's Senior Loan Officer Opinion Survey. We read only the abstract (#1628). It reports that "credit standards strongly dominate loan rates in explaining variation in business loans and output". Timing a high-yield bond fund each quarter on the level of net tightening is this repository's step, not the authors' claim.

For the weighting, Ledoit and Wolf (2004) shrink the sample covariance matrix toward a target in which each asset keeps its own variance and each pair gets the mean sample correlation. They test it on US stocks, and they note that the constant-correlation target "would not be appropriate if the assets came from different asset classes". This portfolio mixes Treasury risk and high-yield credit risk, so it is outside the setting that the source tests. DeMiguel et al. (2009) find that $1/N$ has a higher out-of-sample Sharpe ratio than most optimised portfolios, and always a lower turnover, because the error in the estimated inputs outweighs the gain from optimising. Kritzman et al. (2010) reply that minimum variance with estimation windows of five years or more beats $1/N$, though our review notes that they give no significance test. Our review of their article notes a caution that applies here: a minimum-variance rule loads on series with smoothed, stale returns, which understate volatility. The high-yield sleeve holds a mutual fund that prices once a day, so its returns are stale. Jagannathan and Ma (2003, [review](../../docs/literature/jagannathan-ma-constraints.md)) show that a long-only constraint on minimum variance acts like a shrinkage of the covariance matrix. This book applies both, so its weights already carry two kinds of shrinkage. Neither guards against a sleeve whose spread is zero because it holds bills.

The statistical tests follow the repository's standard literature. Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) give the deflated Sharpe ratio, and Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) give the stepwise multiple test (StepM). Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) shows how serial correlation biases an annualised Sharpe ratio. Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)) give the circular block bootstrap. Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)) give standard errors that stay valid under heteroskedasticity and autocorrelation. Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) give a studentized bootstrap test of a Sharpe-ratio difference. We give its p-value beside a simpler percentile interval. Asness et al. (2012, [review](../../docs/literature/leverage-aversion-risk-parity.md)) compare portfolios at matched volatility, which we do when we scale buy and hold or equal thirds to the book's risk. Within this repository, [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) gives the calendar time that a paper trade needs to establish a Sharpe ratio.

## Method

**Terms and estimators.** A period's *excess return* is its net return less the period's return on three-month US Treasury bills (FRED series `DTB3`), which is the *risk-free rate*. The *Sharpe ratio* over bills is the mean excess return divided by its sample standard deviation, times $\sqrt{P}$, where $P$ is the number of periods a year: 252 for daily returns and 12 for monthly returns. The *Sortino ratio* divides the mean excess return by the downside deviation below a target return of zero. The *maximum drawdown* is the largest fall of compounded wealth from a peak, in percent. *Gross exposure* is the sum of the absolute weights in risky assets, and idle capital earns the bill rate. *Turnover* is the mean sum of absolute weight changes per bar. *Capital efficiency* is the mean excess profit over the mean capital locked in positions. The *cost model* charges Interactive Brokers' US stock commission and half the quoted spread on each fill (`ibkr-us-stocks`), and a short position pays a flat borrow fee of 0.20% a year.

The evaluator gives one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs forward on live data with no money at risk. Under protocol version 11, "paper trade" needs four checks to pass. First, the harness must catch a planted *look-ahead* oracle, which tests for *look-ahead bias*, the use of data before it was public. Second, the *deflated Sharpe ratio* (DSR) must be 0.95 or more. The DSR discounts the Sharpe ratio for *data snooping* over the trials of a family. Third, StepM, the *multiple-testing correction*, must reject zero alpha at a family-wise error of 10%. Fourth, the unit's Sharpe ratio over bills, after costs and tax, must beat its benchmark's. *Survivorship bias* arises when delisted assets leave a sample. This universe is two named funds, so the check does not apply. Data before a source's sample end are *in-sample*, and data after it are *out-of-sample*. No source tests this combination of sleeves, so the portfolio names no source date, and the whole history is in-sample for the combination.

**The members.** Each sleeve holds Treasury bills when its signal is off:

- `fomc-window-tlt` holds `TLT` (iShares 20+ Year Treasury Bond ETF) from 24 hours before each scheduled FOMC statement to 24 hours after it.
- `tlt-auction-intraday-pressure` holds `TLT` short from 10:30 to 12:30 ET, and long from 13:30 to 16:00 ET, on the day of each 10-year, 20-year and 30-year auction.
- `vwehx-lending-standards-level` decides at the start of each quarter. It holds `VWEHX` (Vanguard High-Yield Corporate Fund) when the net share of banks that tighten standards on commercial and industrial loans (`DRTSCILM`) is zero or less, as published then.

The evaluator rejects each member alone. `fomc-window-tlt` has a Sharpe ratio of 0.34 from 2002 (DSR 0.482 over its family), `tlt-auction-intraday-pressure` has 0.29 (DSR 0.926), and `vwehx-lending-standards-level` has 0.34 from 1990 (DSR 0.830).

**The weighting.** At each bar $t$, the portfolio reads each sleeve's current holdings, and computes the returns that those holdings would have earned over the last $W = 140$ bars. Let $\hat{S}_t$ be their sample covariance matrix and $F_t$ the constant-correlation target. The shrunk matrix is

$$
\hat{\Sigma}_t = \hat{\delta}_t F_t + (1 - \hat{\delta}_t)\,\hat{S}_t,
$$

where $\hat{\delta}_t \in [0, 1]$ is Ledoit and Wolf's (2004) estimate of the best shrinkage intensity. The weights $w_t$ minimise $w^\top \hat{\Sigma}_t w$ subject to $w \ge 0$ and $\sum_i w_i = 1$. A sleeve whose holdings show no spread over the window gets weight zero. A sleeve in bills has no holdings, so it gets weight zero, and the other sleeves share the whole book. When no sleeve shows spread, the weights are equal. The portfolio's return at bar $t$ is

$$
r_{p,t} = \sum_{i} w_{i,t}\, r_{i,t} - c_t,
$$

where $r_{i,t}$ is sleeve $i$'s return and $c_t$ is the bar's trading cost. The record keeps only each sleeve's mean weight. To see the weights by pattern, we regress the book's excess return on the active sleeves' excess returns, with no intercept, over the bars of each pattern of active sleeves.

**Data, bars, costs and tax.** The recorded backtest spans 3 January 1980 to 15 December 2026, in 54,677 bars. It reads Yahoo Finance's daily adjusted closes of `VWEHX` from 1980, Alpha Vantage's hourly bars of `TLT` from 30 July 2002, FRED's `DTB3` and `DRTSCILM`, and the scheduled FOMC and Treasury auction calendars. The `DRTSCILM` release dates come from ALFRED from 2010, and from the Federal Reserve's survey archive before that. So the grid has daily bars to July 2002 and hourly bars after it. Before July 1990, `DRTSCILM` has no value and `TLT` does not exist, so the portfolio holds only bills. The auction sleeve holds short positions, which the harness's UK *tax regime* does not cover, so the portfolio runs before tax. The benchmark is buy and hold of `TLT` and `VWEHX`.

**Tests.** `scripts/bonds_minvar_study.py` compounds the bar returns into 11,834 daily and 564 monthly returns, with the helpers of the equal-weight paper's study. On each span, it compares the book with buy and hold and with the equal-weight trial. Let $k$ be the ratio of the yardstick's excess-return volatility to the book's. The yardstick scaled to the book's risk is

$$
r_{y,\text{scaled},t} = r_{f,t} + \frac{1}{k}\left(r_{y,t} - r_{f,t}\right),
$$

which uses the full span's volatility and is a yardstick, not a tradable rule. We test the mean difference between the book scaled by $k$ and the yardstick with Newey–West standard errors, with $\lfloor 4(T/100)^{2/9} \rfloor$ lags for $T$ periods. A paired circular block bootstrap (Politis & Romano, 1992) gives a 95% interval for the difference in annualised Sharpe ratio, with 5,000 draws, seed 0, and blocks of 63 days or 6 months. The studentized bootstrap of Ledoit and Wolf (2008) gives a two-sided p-value for the same difference, with 4,999 draws in the same blocks. The DSR over the family's two trials uses the variance of the two trials' Sharpe ratios on the same bars. To compare the two clocks, the script reads the record from before #3552 out of git history, at the commit before the change.

**Figures.** Figure 1 animates, because the argument concerns how wealth and drawdowns build up over four eras: bills only (1980–1990), credit only (1990–2002), all three sleeves (2002–2013), and after 2013.

## Does the portfolio pass the harness, and by how much?

The record of 16 December 2026 passes every check that the verdict needs, but two of them pass by small margins. Over the 54,677 bars, the book earns 5.08% a year net, against 5.74% for buy and hold, with a volatility of 3.57% against 6.71%. Its Sharpe ratio over bills is 0.26 against 0.25, its Sortino ratio 0.39 against 0.39, and its maximum drawdown 20.5% against 28.7% (Table 1). The look-ahead oracle is caught, StepM rejects zero alpha, and the mean gross exposure is 56.7%, which is above the floor of 1%.

The excess check passes by 0.000120 in the Sharpe ratio per bar: 0.007597 for the book against 0.007477 for buy and hold. That margin is 1.6% of the book's own Sharpe ratio per bar. The book's mean return per bar trails buy and hold's by 0.0000068, so the check passes only because protocol version 11 compares Sharpe ratios and not mean returns (#2948). The recorded DSR is 0.962 against the level of 0.95, over one trial.

Four warnings qualify the verdict. First, the book fails the shared pool's test: random timing with the same exposure matches its return with a p-value of 0.571. Second, the DSR counts one trial, because a portfolio spec has no `family` field (#1554). Third, the lower tail exponent is 0.79, far below 4, so the standard errors that rest on kurtosis, the DSR's among them, may be too small. Fourth, the book is before tax, and its shorts pay a flat borrow fee.

**Table 1.** The recorded backtest, 1980–2026, on its 54,677 bars, net of costs and before tax, for the minimum-variance book, the family's equal-weight trial, and buy and hold.

| | Minimum variance | Equal thirds | Buy and hold |
| --- | ---: | ---: | ---: |
| Return a year | 5.08% | 4.85% | 5.74% |
| Volatility | 3.57% | 1.47% | 6.71% |
| Sharpe ratio over bills | 0.26 | 0.46 | 0.25 |
| Sortino ratio | 0.39 | 0.67 | 0.39 |
| Maximum drawdown | 20.5% | 6.2% | 28.7% |
| Mean gross exposure | 56.7% | 20.9% | |
| Turnover a bar | 3.84% | 1.64% | |
| Costs, per unit of starting capital | 4.55 | 0.74 | |
| Verdict | paper trade | paper trade | |

Figure 1 shows how the three paths build up. The book grows a little more slowly than buy and hold from the mid-1990s, and the gap widens after 2013. Its deepest fall, 19.1% on month-end values, ran from July 2020 to October 2022. In the first three quarters of 2022, the credit sleeve held `VWEHX` through the bond sell-off, and the book gave it most of its weight.

![Figure 1: animated month-end growth of 1 and drawdown from peak, 1980 to 2026](media/wealth.svg)

**Figure 1.** Month-end growth of 1 (top) and drawdown from peak in percent (bottom), net of costs and before tax, from 1980 to 2026, for the minimum-variance book, the equal-thirds book and buy and hold. The vertical lines mark July 1990 (the credit sleeve starts), July 2002 (the `TLT` sleeves start) and 2014. The animation builds the paths one era at a time, and the last frame shows the whole record.

## What changed the verdict?

The verdict changed because the backtest changed how it read one member, not because any member's own returns changed. Before #3552, the portfolio asked every member for new targets at each of its hourly bars. The credit sleeve's rule reads the newest published survey, so inside the portfolio it switched as soon as a survey came out, in the middle of a quarter. In its own run, it decides only at the start of each quarter. After #3552, each member decides at its own horizon inside the portfolio too.

The evidence for this mechanism is in the bars before July 2002, when the credit sleeve is the only member that can trade. On those bars, the old book should hold `VWEHX` exactly when the credit sleeve's own record does. It departs from the record eight times, on 6 August 1992, 9 November 1992, 7 May 1993, 7 February 1996, 7 May 1996, 9 February 1998, 7 May 1998 and 9 November 1998. Each date falls between the 5th and the 9th of February, May, August or November, which are the weeks in which the Federal Reserve publishes the survey. Across the whole record, 5,769 of the 54,669 shared bars differ between the two books. The members' own return series differ only in the last two days of the record, where the data's end moved.

The change moved the book's return by 0.1% or more in 19 of the years from 1990, in both directions (Figure 2). Of those years, 28 differ at all. The largest gain was 12.0% in 2020, and the largest loss was 7.0% in 2022. On the full record, the Sharpe ratio over bills rose from 0.23 to 0.26, the drawdown fell from 23.6% to 20.5%, and the DSR rose from 0.940 to 0.962. The excess check moved from −0.000850 to +0.000120 per bar, and StepM moved from "does not reject" to "rejects". Three checks thus crossed their levels on one change of clock.

![Figure 2: the change in each year's return when each member decides at its own horizon](media/clock.svg)

**Figure 2.** Each year's return of the book under the new clock, over its return under the old clock, minus 1, in percent, net of costs and before tax, from 1990 to 2026. Under the old clock, the quarterly credit sleeve decided at every hourly bar.

The new clock is the right one, because it runs each member as its own record does, and as the live tick does. But the size of the swing is itself a finding. A verdict that three checks give or take on a change to when one sleeve reads a quarterly survey rests on a small number of quarterly decisions. The credit sleeve makes about 146 such decisions from 1990 to 2026. Before 2002, the two clocks differ in when eight of them take effect.

## Does the portfolio beat buy and hold?

No test that this paper runs separates the book from buy and hold, and most put it behind. The headline comparison uses the record's mixed bars: daily before 2002 and hourly after. On daily returns over 1980–2026, the book's Sharpe ratio is 0.27 against 0.25 (Table 2). On monthly returns it is 0.21 against 0.23, so the lead reverses.

The fall from daily to monthly comes from stale prices. `VWEHX` prices once a day, at its net asset value, which smooths its returns. The book's daily excess returns have a first-order autocorrelation of 0.18, against 0.03 for buy and hold, and Lo (2002) shows that positive autocorrelation inflates an annualised Sharpe ratio. At the monthly frequency, the book's autocorrelation is −0.02, and its Sharpe ratio falls by 0.05. Buy and hold's falls by only 0.02.

**Table 2.** Annualised Sharpe ratio over bills, by span and frequency, net of costs and before tax. The last three columns are the members alone, on the book's grid.

| Span | Frequency | Minimum variance | Equal thirds | Buy and hold | Credit | FOMC | Auction |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1980–2026 | Daily | 0.27 | 0.46 | 0.25 | 0.39 | 0.24 | 0.21 |
| 1990–2002 | Daily | 0.52 | 0.49 | 0.35 | 0.52 | 0.00 | 0.00 |
| 2002–2013 | Daily | 0.69 | 0.85 | 0.63 | 0.98 | 0.13 | 0.76 |
| 2014–2026 | Daily | −0.08 | 0.32 | 0.09 | −0.03 | 0.54 | −0.01 |
| 2002–2026 | Daily | 0.26 | 0.57 | 0.34 | 0.42 | 0.33 | 0.30 |
| 1980–2026 | Monthly | 0.21 | 0.38 | 0.23 | 0.27 | 0.22 | 0.20 |
| 1990–2026 | Monthly | 0.24 | 0.43 | 0.31 | 0.31 | 0.25 | 0.23 |
| 2002–2026 | Monthly | 0.21 | 0.47 | 0.33 | 0.29 | 0.30 | 0.28 |
| 2014–2026 | Monthly | −0.05 | 0.26 | 0.09 | −0.01 | 0.53 | −0.01 |

The book's daily lead, and its small monthly deficit, also depend on the decade of bills before 1990, when it earns the bill rate with no risk, and buy and hold holds `VWEHX`. From July 1990, the book trails buy and hold on monthly returns, 0.24 against 0.31. From 2002, when all three sleeves trade, it trails 0.21 against 0.33. After 2013, it has a negative Sharpe ratio, −0.05 against 0.09.

The paired bootstrap shows that no span gives the book a lead that can be told from zero (Table 3). On monthly returns over 1980–2026, the difference in Sharpe ratio is −0.02, with a 95% interval of −0.33 to +0.28. Of the 5,000 draws, 56.1% put the book at or below buy and hold. That share rises to 65.9% from 1990, 73.6% from 2002 and 70.5% from 2014. On daily returns over 1980–2026, the share is 46.2%, the only span where the book leads at all. No studentized p-value against buy and hold is below 0.57.

**Table 3.** The book against buy and hold on monthly returns. $k$ is buy and hold's excess volatility over the book's. "B&H scaled" holds $1/k$ of buy and hold and the rest in bills. "Book scaled" is the mean annual excess of the book levered by $k$ over buy and hold, with its Newey–West t-statistic. The bootstrap uses 6-month blocks and 5,000 draws, and the alpha comes from a regression on buy and hold's excess return.

| Span | $k$ | B&H scaled: return (drawdown) | Book scaled: excess (t) | $\Delta$ Sharpe [95% interval] | Share of draws at or below 0 | Studentized $p$ | Alpha a year (t) |
| --- | ---: | --- | --- | --- | ---: | ---: | --- |
| 1980–2026 | 1.66 | 5.18% (15.9%) | −0.17% (−0.15) | −0.02 [−0.33, +0.28] | 56.1% | 0.89 | +0.48% (0.81) |
| 1990–2026 | 1.43 | 4.25% (18.5%) | −0.49% (−0.43) | −0.07 [−0.39, +0.24] | 65.9% | 0.69 | +0.41% (0.56) |
| 2002–2026 | 1.35 | 3.56% (19.6%) | −0.90% (−0.64) | −0.11 [−0.48, +0.24] | 73.6% | 0.58 | +0.25% (0.25) |
| 2014–2026 | 1.29 | 2.36% (20.8%) | −1.07% (−0.54) | −0.14 [−0.66, +0.37] | 70.5% | 0.62 | −0.59% (−0.41) |

At matched risk, the drawdown advantage also goes. Buy and hold scaled down to the book's monthly volatility (0.60 of it in the funds, the rest in bills) earns 5.18% a year over 1980–2026, against the book's 5.07%. Its maximum monthly drawdown is 15.9%, against the book's 19.1%. On daily returns, scaled buy and hold has a drawdown of 14.5% against the book's 20.3%. So the book's smaller drawdown in Table 1 comes from holding less risk, not from timing the risk that it holds.

## Why does minimum variance trail equal thirds?

The family's other trial holds the same three sleeves in fixed thirds. It beats this book over the full record and on every span from 2002, though not from 1990 to 2002, when only the credit sleeve trades (Table 2). On monthly returns over 1980–2026, its Sharpe ratio is 0.38 against 0.21, and its drawdown 5.6% against 19.1%. The paired bootstrap puts the minimum-variance book at or below equal thirds in 99.3% of draws over 1980–2026, 99.6% from 2002 and 100% from 2014. The studentized test agrees that this gap is not chance: its p-value is below 0.01 on every span, on days and on months. Equal thirds levered to the book's monthly volatility (2.6 times) would earn 5.85% a year with a drawdown of 15.6%, against the book's 5.07% and 19.1%. A regression of the book's monthly excess return on equal thirds' gives a beta of 2.40 and an annual alpha of −0.61% (t = −2.12), with an $R^2$ of 0.85. The book is, in effect, equal thirds levered 2.4 times with a cost.

The weights explain why. From July 2002, zero sleeves hold risk on 44.8% of hourly bars, and the credit sleeve alone holds it on 40.7%. The auction sleeve alone holds it on 4.5%, the FOMC sleeve alone on 3.3%, and two or more sleeves on 6.7%. Minimum variance gives a sleeve in bills a weight of zero, so a sleeve that holds risk alone gets the whole book. On the bars where only the credit sleeve holds risk, the fitted weight on that sleeve is 1.00. On the bars where only one `TLT` sleeve holds risk, it is 0.90. Equal thirds give each of them one third. So minimum variance does not diversify in time: it concentrates the book on whichever sleeve is active, and it nearly triples the book's exposure. Its mean gross exposure is 56.7% against 20.9%, its turnover 3.84% a bar against 1.64%, and its costs 4.55 against 0.74 per unit of starting capital.

When sleeves overlap, the covariance favours `VWEHX`. On the 3.0% of bars where the FOMC and credit sleeves both hold risk, the fitted weights are 0.33 on the FOMC sleeve and 0.61 on the credit sleeve. `VWEHX` has one price a day, at its net asset value, so its returns are stale. The credit sleeve's daily excess returns have a first-order autocorrelation of 0.25, and a fund priced once a day also shows less covariance with `TLT` than it truly has. Our review of Kritzman et al. (2010) warns that minimum variance loads on such smoothed series. `VWEHX` is also less volatile than `TLT` in fact, and no test here separates the two causes. Ledoit and Wolf's (2004) target also assumes one correlation for every pair, which they say does not suit assets from different classes. The record's mean weights are 0.65 on the credit sleeve, 0.18 on the FOMC sleeve and 0.18 on the auction sleeve.

This weighting decides which sleeve carries the book in each era. From 1990 to 2002, only the credit sleeve trades, so both books match it, and the minimum-variance book has 0.52 daily, the credit sleeve's own Sharpe ratio, at three times equal thirds' volatility. From 2002 to 2013, the credit sleeve earns 0.98 and the auction sleeve 0.76, and the book earns 0.69. After 2013, the credit sleeve earns −0.03 and the auction sleeve −0.01. Only the FOMC sleeve earns a positive Sharpe ratio, 0.54. Equal thirds keep that sleeve at one third of the book, and stay positive at 0.32. Minimum variance gives most of the book to the credit sleeve, which held `VWEHX` into the bond sell-off of 2022, and the book's Sharpe ratio falls to −0.08.

## Does the verdict survive the family's trial count?

It does not. The record counts one trial, because a portfolio spec cannot name a family (#1554). The family has two trials: this book and equal thirds. Over the two trials, with the variance of their Sharpe ratios on the same bars, the DSR is 0.901 per bar and 0.867 on daily returns (Figure 3). Both are below the level of 0.95, which would make the verdict "rejected". Even over one trial, the probabilistic Sharpe ratio on daily returns is 0.936, below the level. Only the per-bar value over one trial, 0.962, passes, and that value rests on the stale hourly prices of `VWEHX`.

![Figure 3: the monthly Sharpe ratios by span, and the PSR and DSR by trial count](media/margins.svg)

**Figure 3.** Left: the annualised Sharpe ratio over bills on monthly returns, net of costs and before tax, for the minimum-variance book, buy and hold and the equal-thirds book, over three spans. Right: the probabilistic Sharpe ratio over one trial and the deflated Sharpe ratio over the family's two trials, per bar and on daily returns, against the level of 0.95.

The count of two is itself a floor. The author chose the members after reading their records, as the portfolio's thesis says. The ten hourly bond rules in the registry were all rejected before the draw, and three of them were chosen. No DSR here charges for that choice.

## What do factors and costs explain?

The Fama–French five factors and momentum explain 2.3% of the book's daily variance. The loading on the equity market factor is 0.029 (standard error 0.005), and on the size factor it is 0.020 (0.005). The annual alpha is 0.70% with a standard error of 0.62%, so it is not distinguishable from zero. With the Carhart four factors, the alpha is 0.74% (0.61%). These are equity factors, and they omit the term and credit premia that drive the book, so we expect a low $R^2$ (#1919).

Costs take 19% of the book's Sharpe ratio before costs, which is within the evaluator's limit of one third. They are six times the cost of equal thirds, because the book moves its whole weight each time a sleeve becomes active or idle. Capital efficiency is 1.62%, against 3.12% for equal thirds.

## Discussion

The results give a clear answer on this book. The verdict "paper trade" passes on the record's mixed bars, over one trial. It does not pass on monthly returns, it does not pass over the family's two trials, and it did not pass on the record that the backtest made before #3552. Each of these is a fair reading of the same data. The verdict depends on the one reading that is most favourable.

The weighting is the reason for the weak result. DeMiguel et al. (2009) and Kritzman et al. (2010) test minimum variance, and Ledoit and Wolf (2004) test a tracking-error optimiser, all on assets that are always invested. Here minimum variance treats a sleeve in bills as an asset with no risk. On sparse event sleeves, that makes it a switch that puts the whole book in whichever sleeve is active. It then favours the sleeve whose stale price hides its risk. Equal thirds avoid both effects, at a third of the cost, which supports DeMiguel et al.'s (2009) argument for $1/N$ when the inputs of an optimiser are poor. It is not a test of Kritzman et al.'s (2010) claim, whose minimum variance uses long windows of assets that are always invested.

Another explanation is that the post-2013 losses of the credit and auction sleeves are noise. A quarterly credit rule makes about 50 decisions in 13 years, and a few of them, such as holding `VWEHX` into 2022, decide its result. The auction sleeve's decay is consistent with the abstract of Fleming et al. (2026), which reports that price pressure has not increased in recent years, partly because non-dealer buyers now absorb more auction supply. If both sleeves recover, minimum variance would gain more than equal thirds, because it gives the credit sleeve more weight. But a paper trade cannot tell that recovery from noise in any practical time.

The verdict's history also bears on the evaluator. The excess check under protocol version 11 compares two Sharpe ratios with no test of their difference. Here it passed by 1.6% of the book's own Sharpe ratio, on bars whose frequency changes partway through the record. A check that a significance test or a monthly frequency would reverse is weak evidence for a verdict that leads to a paper trade (#3583).

## Limitations

- **Source reviews are incomplete.** For Hillenbrand (2025, #1084), Lown and Morgan (2006, #1628) and Fleming et al. (2026, #1810), we read only the abstracts and summaries.
- **The trial count.** The DSR over two trials does not charge for choosing the members after reading their records, or for the draw that suggested the weighting (#1554).
- **We fit the weights.** The record keeps only the mean weights. The weights by pattern come from regressions on the bars of each pattern. They show the size of the weights, but costs and VWEHX's flat hours add noise to them.
- **Before tax, with a flat borrow fee.** The short `TLT` positions turn off the UK tax model and pay a flat fee of 0.20% a year. `VWEHX` is not a UK reporting fund (#2746), so its gains would be taxed as income in live trading.
- **Stale prices and mixed bars.** `VWEHX` prices once a day, which biases the per-bar Sharpe ratio, the per-bar DSR and the weights. We did not test an hourly high-yield ETF in its place.
- **Equity factors only.** The factor regressions omit term and credit factors (#1919). The lower tail exponent of 0.79 means that standard errors based on finite moments may be too small.

## Conclusion

Shrunk minimum variance on three sparse bond sleeves earns the verdict "paper trade" on a knife-edge. On the record's bars, its Sharpe ratio over bills beats buy and hold's by 0.000120 per bar, and its DSR is 0.962 over one trial. The verdict appeared only when a fix to the backtest changed when one quarterly sleeve read its survey. On monthly returns, the book's Sharpe ratio of 0.21 is below buy and hold's 0.23, and over the family's two trials its DSR is 0.901 per bar and 0.867 daily, both below 0.95. The weighting concentrates the book on whichever sleeve is active and favours the stale-priced credit fund, so the book trails its family's equal-thirds trial over the full record and on every span from 2002 (Table 2). The evidence does not support moving this book beyond a paper trade.

**What could make it fail.** Capacity does not bind for `TLT` or `VWEHX` at a family office's size, but the fund's rules on frequent trading could limit the credit sleeve's round trips. Crowding is a risk, because FOMC dates, auction calendars and the loan officer survey are all public. Fleming et al. (2026) report that auction price pressure has not increased in recent years, partly because non-dealers absorb more supply. Changes in the market's rules could also end an edge: a new FOMC schedule, new auction times, or a change in when the Federal Reserve publishes its survey. The forward record would refute the book if its monthly Sharpe ratio stays below buy and hold's over the paper trade. It would also refute the book if the credit sleeve, which carries most of its weight, earns less than bills over eight or more quarters.

**What paper trading must show.** Following [How Long Must a Paper Trade Run?](../paper-trading-length/README.md), establishing a live annual Sharpe ratio $S$ at a one-sided level of 5% with 80% power takes $6.18 / S^2$ years. At the record's Sharpe ratio of 0.26, that is 92 years. At the monthly Sharpe ratio of 0.21, it is 138 years, and at the monthly ratio from 2002, also 0.21, it is 137 years. No paper trade can establish the book, and the book's monthly lead over buy and hold is negative, so there is no lead to establish. A paper trade of two to three years can only check three things. First, the costs of moving the whole weight between sleeves must stay near the modelled 19% of the Sharpe ratio. Second, the credit sleeve must earn more than bills while it holds most of the book. Third, the book must not fall further behind equal thirds, whose own paper finds a weak case. Unless all three hold, the book should not go live, and the family's equal-thirds trial is the better candidate of the two.

## References

- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). *Leverage aversion and risk parity*. Financial Analysts Journal, 68(1), 47–59. [doi.org/10.2469/faj.v68.n1.1](https://doi.org/10.2469/faj.v68.n1.1).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Fleming, M. J., Liu, W., & Nguyen, G. (2026). *Intraday price pressure and order flow around U.S. Treasury auctions*. Federal Reserve Bank of New York Staff Report 1188. [doi.org/10.59576/sr.1188](https://doi.org/10.59576/sr.1188).
- Hillenbrand, S. (2025). *The Fed and the secular decline in interest rates*. The Review of Financial Studies, 38(4), 981–1013. [doi.org/10.1093/rfs/hhae089](https://doi.org/10.1093/rfs/hhae089).
- Jagannathan, R., & Ma, T. (2003). *Risk reduction in large portfolios: Why imposing the wrong constraints helps*. The Journal of Finance, 58(4), 1651–1683. [doi.org/10.1111/1540-6261.00580](https://doi.org/10.1111/1540-6261.00580).
- Kritzman, M., Page, S., & Turkington, D. (2010). *In defense of optimization: The fallacy of 1/N*. Financial Analysts Journal, 66(2), 31–39. [doi.org/10.2469/faj.v66.n2.6](https://doi.org/10.2469/faj.v66.n2.6).
- Ledoit, O., & Wolf, M. (2004). *Honey, I shrunk the sample covariance matrix*. Journal of Portfolio Management, 30(4), 110–119. [doi.org/10.3905/jpm.2004.110](https://doi.org/10.3905/jpm.2004.110).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Lown, C., & Morgan, D. P. (2006). *The credit cycle and the business cycle: New findings using the loan officer opinion survey*. Journal of Money, Credit and Banking, 38(6), 1575–1597. [doi.org/10.1353/mcb.2006.0086](https://doi.org/10.1353/mcb.2006.0086).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the Limits of Bootstrap (pp. 263–270). Wiley. [Purdue Statistics technical report](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

Every table and figure comes from the recorded backtests in `backtests/portfolios/`, and from the record before #3552 in git history. The bootstraps use seed 0 and 5,000 draws. Run:

```bash
uv run python scripts/bonds_minvar_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_papers.py tests/test_unit_papers.py tests/test_paper_figures.py -q
```

To rerun the backtest itself, run `uv run python scripts/backtest_portfolios.py --only bonds-hourly-events-credit-minvar`.

### Weights by pattern of active sleeves

**Table 4.** Hourly bars from July 2002 to December 2026 (48,978 bars) by the set of sleeves that hold risk, with the weights fitted on those bars. A dash means that the sleeve is in bills.

| Active sleeves | Bars | Share | FOMC weight | Auction weight | Credit weight |
| --- | ---: | ---: | ---: | ---: | ---: |
| none | 21,949 | 44.8% | – | – | – |
| credit | 19,927 | 40.7% | – | – | 1.00 |
| auction | 2,184 | 4.5% | – | 0.90 | – |
| FOMC | 1,640 | 3.3% | 0.90 | – | – |
| auction and credit | 1,573 | 3.2% | – | 0.30 | 1.01 |
| FOMC and credit | 1,473 | 3.0% | 0.33 | – | 0.61 |
| all three | 126 | 0.3% | 0.23 | 0.12 | 0.51 |
| FOMC and auction | 106 | 0.2% | 0.58 | 0.16 | – |

The fit for the auction and credit sleeves together sums to more than one, because on most of those hours `VWEHX` has no price change, and the fit cannot separate the credit sleeve's weight from noise. Table 4 supports the text's claim that a sleeve active alone gets most of the book, more than it supports any one weight in the overlaps.

### Models

Claude Opus 5.5 proposed the analysis, wrote the study and figure scripts, and drafted this paper from the recorded backtests in the repository. A separate agent checked the citations against the sources and the review pages.
