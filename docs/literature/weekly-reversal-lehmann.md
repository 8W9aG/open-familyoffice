# Fads, Martingales, and Market Efficiency

**Citation.** Bruce N. Lehmann (Graduate School of Business, Columbia University). "Fads, Martingales, and Market Efficiency". NBER Working Paper 2533, March 1988. [nber.org/papers/w2533](https://www.nber.org/papers/w2533). The published version is in the *Quarterly Journal of Economics* 105(1), 1990, pp. 1–28, [doi.org/10.2307/2937816](https://doi.org/10.2307/2937816). The issue's citation matches the journal version, which I did not read. The working paper names no funding. It is part of NBER's program in Financial Markets and Monetary Economics.

**Status.** **Planned.** #425 lists "weekly short-term reversal" as a candidate strategy, and this page gives its rule. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the NBER working paper, 37 pages. The journal version is behind a paywall. The PDF is a scan with an OCR text layer, which I extracted with `pdftotext`. A subagent read the whole text, and I checked 25 of its quotes and table rows against it. The OCR garbled most equations, so I rebuilt the weights from the prose. It also split some digits in the tables. I take numbers from the prose where it states them. Where a number appears only in a table, the findings table says so. The subagent recomputed each t-statistic from its row's mean and standard deviation, and most matched, so the table digits are probably right. The journal version may differ from the working paper in sample or numbers.

## Summary

**Claim.** Stocks that rose most in one week fall the next week, and stocks that fell most rise. A portfolio that buys last week's losers and sells last week's winners earned profits in almost every week from 1962 to 1986. The author reads this as "overwhelming rejection" of efficiency in frictionless markets.

**Method.**

- **Universe:** every stock on the NYSE and AMEX, from CRSP daily returns, July 1962 to December 1986. There is no price or size filter. A stock must be listed in the week of the signal and k weeks later.
- **Week:** Wednesday to Tuesday, "to minimize the number of days that exchanges were closed." The portfolio buys at Tuesday's close and sells at the next Tuesday's close.
- **Weights:** each stock's weight is minus its return last week less the equal-weighted mean return of all the stocks. The author divides the weights by the sum of the positive deviations. So the portfolio is one dollar long and one dollar short, and costs nothing to hold before financing.
- **Variants:**
  - the signal from the first four days of the week only, Wednesday to Monday, which skips Tuesday's close and the bid-ask bounce on it.
  - signals lagged 2, 3, 4, 13, 26 and 52 weeks.
- **Horizon:** the weekly profits summed over 26 weeks, set in advance, and also over 1, 4, 13 and 52 weeks.
- **Costs:** a one-way cost per dollar traded, from 0.05% to 0.40%, charged on the change in each weight.
- **Test:** a sign test, nonzero profits of the same sign in each of the 49 six-month periods. The t-statistics are the mean over its standard error, with no correction for autocorrelation or for the number of tests.

**Findings, as the source reports them.** Per dollar long and dollar short, gross unless stated.

| Setting | Measure | Number | From |
| --- | --- | --- | --- |
| One-week signal, one-week hold, 1,276 weeks | mean profit a week, standard deviation, t | 1.79%, 1.56%, 41.07 | Table 1, Panel A |
| The same, four-day signal | mean profit a week, standard deviation, t | 1.21%, 1.44%, 30.02 | Table 1, Panel B |
| Both one-week strategies | share of weeks with a profit | between 85% and 94% | prose |
| Both, 26-week profits | share of the 49 half-years with a profit | all | prose |
| Both, the two legs | the losers' mean return a week / the winners' | 0.86% to 1.24% / −0.35% to −0.55% | prose |
| The same | correlation of the two legs | 0.851 and 0.873 | prose |
| Lag of 2 weeks | share of the 49 half-years with a profit | all | prose |
| Lags of 13, 26 and 52 weeks | mean profit a week | below 0 | Table 1, Panels F to H |
| $100 million long and short, 0.10% one-way, 26 weeks | mean profit, one-week and four-day signals | $38.77 million and $23.74 million | prose |
| Both one-week strategies | turnover | "approximately three dollars a week per dollar long" | prose |
| The same | one-way cost at which the mean profit is about 0 | 0.40% | footnote 27 |
| The two-week lag | after costs of 0.20% | a loss | Table 5, Panel C |

The four-day signal's 26-week profit at 0.40% is 0.0059 per dollar, t = 0.45. The one-week signal still earns 0.1537 at 0.40% (Table 5). So footnote 27's break-even of 0.40% fits the four-day signal, not the one-week one. The author says that "most of the measured profits comes from the long and not the short positions."

## Where the claims go beyond the evidence

**The universe looks ahead.** A stock must be listed both in the week of the signal and k weeks later. An investor at the time can't know that. The author states this bias in footnote 15, and judges it small. For a reversal strategy it isn't small in principle: a loser that delists is the long leg's worst case, and the sample leaves it out.

**The bid-ask bounce is in the one-week result.** A trade at the bid makes the week's return low, and the next trade at the ask makes it rebound. The author states that "Eighty percent of the price movements over successive transactions are between the bid and asked prices". The four-day signal is the fix, and it cuts the weekly mean from 1.79% to 1.21%. The rest of the gap to zero may still be bounce in Monday's close.

**The costs are too low for the trades.** The portfolio trades "more than two thousand stocks" each week, with no size filter, and about three dollars a week for each dollar long. The costs tested run from 0.05% for floor traders to 0.40%. The paper measures no spread. The author states that total costs could "greatly exceed the out-of-pocket costs" and the author judges price pressure and short-sale limits without measuring them.

**The profits are too smooth to be real.** A weekly mean of 1.79% with a standard deviation of 1.56% gives a Sharpe ratio of about 8 a year. That is my own calculation, not the paper's. A number that large points to a friction the model leaves out, as the author's own caveats allow.

**The author set the choices in advance, after reading the monthly results.** The author set the 26-week horizon and the tests before the run, and treats market efficiency as the null. That is to the author's credit. The author also states having read the monthly reversal papers first, "one kind of retrospective bias that cannot be easily mitigated." There is no correction for the seven lags and five horizons reported.

**One small out-of-sample check.** The 1986 data arrived after the first draft, and the results held. That is one year. The paper's figure shows no decline over time, but it ends in 1986.

## Use in this repo

**The strategy rule, for #425.** A strategy unit can state the rule as the paper does:

- **Signal:** the stock's return over the last week, Wednesday to Monday, less the mean return of the universe. The four-day signal is the default. The one-week signal counts as a second trial, and it carries the bid-ask bounce.
- **Universe:** US stocks, at the weekly horizon (`HORIZONS` in `open_familyoffice/units.py`).
- **Rebalance:** each Tuesday at the close, with a one-week hold.
- **Sizing:** minus the deviation from the mean, scaled so that the long side and the short side are equal.

`select` refuses absolute weights that sum to more than 1, so the long and short sides are 0.5 each. The financing charge (#554) applies the borrow fee to the short half.

**Costs decide it (point 2).** The paper's break-even is about 0.40% one way for the four-day signal. The cost model here charges each fill half the spread that `spreads.py` estimates from daily high, low and close, plus the venue's fee (#9, #255). At about three dollars of trades a week per dollar long, a one-way cost of c costs about 3c a week. So a spread estimate of 0.8%, a one-way cost of 0.4%, takes the whole gross profit. Two pages here bound the result, though for a monthly reversal, not this weekly one:

- `trading-costs-anomalies.md`: short-run reversal earns 0.37% a month gross and loses 1.28% a month net, with a cost of 1.65% a month, value-weighted, 1963 to 2012.
- `replicating-anomalies.md`: with value weights and NYSE breakpoints, short-term reversal earns −0.26% a month (t = −1.31), against −1.99% (t = −12.55) in the original.

Both show that the monthly effect lives in small stocks and doesn't survive costs. A weekly version trades about four times as often. A repo run should report the gross and net results side by side, and the turnover, as O12 of `docs/soundness.md` asks.

**Decay (point 3).** The paper's sample ends in 1986, and it shows no decline to then. The repo has no review of later evidence on weekly reversal. Lo and MacKinlay (1990, `contrarian-profits-overreaction.md`) find that about half of a weekly contrarian strategy's expected profit comes from cross-effects, not overreaction. `post-publication-decay.md` predicts a fall of about 58% after publication. A repo run starts decades after publication, so it is nearly all out of sample.

**Survivorship (point 4).** Yahoo keeps no delisted stocks (`registry/datasets/yahoo-finance.yaml`). A reversal strategy buys last week's losers, and the losers include the stocks that will delist. Without them, the long leg misses its worst outcomes, and the result is too high. The paper has the same bias by design, from its rule that a stock must still trade k weeks later. The survivorship check warns on a Yahoo run. `sec-edgar`'s delisting events (Forms 25 and 15) could give the dates, but not a delisting return. A run here should apply a delisting loss to each delisted loser, such as the −30% in `jkp-replication-crisis.md`. It should report the result with and without that loss.

**Trials to count (#7).** These choices count as trials in the ledger:

- the one-week or the four-day signal.
- each lag.
- the holding period.
- the universe's filters on price, size or volume, which the paper doesn't use but a cost-aware version needs.
- equal deviations or ranks for the weights.

**The benchmark (#261).** The strategy has no net exposure, so buy-and-hold of the market is the wrong comparison for its return. Its comparison is the excess return over the bill rate, which `excess_sharpe` (`open_familyoffice/costs/cash.py`) gives. The French library has no weekly reversal factor, and its monthly short-term reversal file isn't registered here.
