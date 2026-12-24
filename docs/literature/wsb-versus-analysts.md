# Democratization of Retail Trading: Can Reddit's WallStreetBets Outperform Investment Bank Analysts?

**Citation.** Tolga Buz and Gerard de Melo (Hasso Plattner Institute, Potsdam). "Democratization of Retail Trading: Can Reddit's WallStreetBets Outperform Investment Bank Analysts?" [arXiv:2301.00170](https://arxiv.org/abs/2301.00170) v1, 31 December 2022, q-fin.ST. Preprint, no venue given. The abstract page shows no journal reference and no later version. The issue gave the year as 2023, which is the year of the arXiv number, not of the submission. The authors release no code or data. The posts come from Pushshift, and the prices and analyst verdicts come from the Yahoo! Finance API. The text states no funding. The authors' earlier paper on the same forum is arXiv:2105.02728, which #513 reviews.

**Status.** **Not applicable**, for a strategy. The signal needs r/wallstreetbets (WSB) posts, which the project can't collect under Reddit's User Agreement (#516). The paper also tests no portfolio, gives no statistics and uses a universe chosen with hindsight.

**Read.** A `web-fetch` subagent read the abstract page and the arXiv HTML on 2026-12-04, in two fetches. It returned the source's own text for every section: the abstract, Sections 1 to 5, Section 5.1 and the references. It transcribed Table 1. It didn't see Figures 1 and 2, only their captions. It saw the lexicon equation only as LaTeX-like text. Nobody read the PDF or the TeX source.

## Summary

**Claim.** Over three months, WSB buy signals on S&P 500 stocks give a higher mean price change than most of 20 large banks' analysts. A moving-average filter improves the WSB signal further.

**Method.**

- **WSB data.** 1,614,976 submissions from January 2018 to March 2022, from Pushshift, without posts that users or moderators deleted. A flair filter keeps 222,301 "proactive" posts, such as DD, YOLO, Discussion and Options, and drops memes, gains and losses.
- **The WSB signal.** A post mentions a ticker in upper case. Single-letter tickers and tickers that are common words need a `$`. A lexicon scores buy words ("buy", "call") less negations ("don't buy"), and the same for hold and sell. The highest score labels the post. The full word lists are not given.
- **Variants.** "WSB (prox)" counts a keyword only within 20 characters of the ticker. A daily consensus needs 50% more buy posts than sell posts. "MA30" and "MA90" keep a buy signal only when the close is below its 30-day or 90-day moving average.
- **Analysts.** Yahoo! Finance verdicts from the 20 banks with the most recommendations, mapped to buy, hold and sell. The full reports are behind a paywall.
- **Universe.** The S&P 500's members as of March 2022, for the whole period.
- **Metrics.** For each signal, the price change after one week, one month and three months. Accuracy is the share of signals with a positive change. The mean change is averaged over signals.
- **Baselines.** The banks. The S&P 500 appears only in the text, and in one remark on the first quarter of 2022.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Signals | WSB buy signals, and their companies | 9,868 on 231 companies |
| Signals | Bank recommendations (buy, hold, sell) | 42,730 (24,097, 16,079, 2,554) |
| WSB accuracy | 1 week, 1 month, 3 months (Table 1) | 0.551, 0.600, 0.699 |
| WSB mean change | The same horizons | 0.532%, 2.240%, 6.947% |
| WSB (MA30) | Accuracy and mean change at 3 months | 0.750 and 9.237% |
| WSB (MA90) | The same | 0.800 and 9.565% |
| WSB (prox) | The same | 0.667 and 4.823% |
| Best bank | BofA Securities at 3 months | 1.000 and 8.442% |
| Banks above WSB's accuracy | 3 months | 3 of 20 |
| Before and after the hype | Accuracy, all buy signals, 2018–2020 against 2021 | 79% against 55% |
| The same | Mean change at 3 months | 8.2% against 7.3% |
| Top stocks found | Of the 56 best performers, 2018 to March 2022 | WSB 27, Citigroup 36 |
| First quarter of 2022 | Mean change at 3 months, S&P 500 against WSB | −13.06% against −12.00% |

## Where the claims go beyond the evidence

**No statistics.** The paper says the filtered WSB signal "significantly outperforms all investment banks". It describes no test, interval or standard error. It doesn't give the number of signals behind each cell. A bank's accuracy of 1.000 suggests a small count.

**No portfolio, costs or risk.** Each signal is scored alone, and the scores are averaged. Overlapping signals on one stock count many times. There is no rule for size, holding or rebalancing, so there is no Sharpe ratio, drawdown, turnover or cost.

**Raw changes in a rising market.** The changes are not net of the market. From 2018 to early 2022 the S&P 500 rose about 80%, as the authors state. So most buy signals on its members show a gain. There is no random or buy-and-hold baseline over the same horizons. The authors treat 50% as the base rate of accuracy, which is not the base rate in a rising market.

**A universe chosen with hindsight.** The universe is the S&P 500 of March 2022, applied back to 2018. Stocks that rose into the index are in it, and stocks that fell out are not. That lifts both sources, but not by the same amount.

**Analyst dates not shown to be point in time.** The paper doesn't say whether Yahoo's verdicts carry their date of issue, or whether Yahoo revises them. It doesn't say when each price change starts.

**Choices made after seeing the results.** The flair set, the lexicon, the 50% consensus, the moving-average windows and the three horizons are all choices. The paper computes a 7-day average, reports 30 and 90, and calls 90 the best. The text stresses the 3-month horizon. The "top performers" use prices to March 2022, which is hindsight by design.

**An inconsistency in the counts.** The abstract gives "more than 16,000 analyst recommendations". Section 3.3 gives 42,730, of which 16,079 are holds.

**Credit.** The authors state that the sample is mostly a rising market and that 2022 results are only "initial". They state that leaving out meme stocks puts WSB at a disadvantage. They grant that investors who follow banks could lift the banks' accuracy.

## Use in this repo

**The measure, period and costs (point 1).** The measure is the hit rate and the mean raw price change of each signal. The period is January 2018 to March 2022. The paper models no costs. "Valuable, free advice" is therefore a claim about raw changes in a rising market, with no null.

**A fair comparison? (point 2).** In part. Both sources use the same stocks and the same horizons. The dates differ: each bank covers a part of the 50 months, and WSB covers all of it. The analyst verdicts are not shown to be point in time, and the universe is not point in time. The harness would need a matched null for each source, such as the same tickers on random dates. `docs/soundness.md` describes the harness's timing, which the paper's rule would need to fit.

**Bradley et al.'s break (point 3).** The sample agrees with the direction, not the size. Accuracy falls from 79% before 2021 to 55% in 2021. The mean change falls only from 8.2% to 7.3%, with no test. `wallstreetbets-research.md` found the signal ended in January 2021, with regressions and controls. This paper's raw changes can't separate a signal from the market's rise, so it doesn't contradict that result. The authors' own words are "not a complete reversal".

**Analyst recommendations as a signal (point 4).** No registered dataset in `registry/datasets/` holds them. Yahoo's feed gives a date with each upgrade or downgrade, but its terms and its revision history are unknown. `alpha-vantage.md` notes that Alpha Vantage keeps a revision history only for analysts' estimates. A collector could store each verdict with its `seen_at` time (`open_familyoffice/store/store.py`), so that its history is point in time from the start of collection. I opened #1899 to review whether a free source gives analyst recommendations with dated history.

**The WSB rule.** The paper's best rule buys an S&P 500 stock on a day with a WSB buy consensus. Its close must be below its 90-day average. It holds three months. The data rule it out here (#516). Every choice in the lexicon and the filter would also count as a trial (#7). So I haven't proposed it as a unit.

**For the maintainer.** No question. The page adds nothing to the decision rule.
