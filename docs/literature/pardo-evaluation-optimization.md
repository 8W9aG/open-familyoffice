# The Evaluation and Optimization of Trading Strategies

**Citation.** Robert Pardo (President, Pardo Capital Limited). *The Evaluation and Optimization of Trading Strategies*, 2nd edition. John Wiley & Sons, Wiley Trading series, 2008, 334 pages. ISBN 978-0-470-12801-5. A revised edition of *Design, Testing, and Optimization of Trading Systems* (1991). A book, not peer reviewed. The book releases no code or data. The author sells the tools that the book uses: the notes name Walk-Forward Analyst and TradeProfiler add-ins "from Pardo Group Limited". The foreword is by William Dunn, whose firm trades Pardo's XT99 system.

**Status.** **Planned.** #11's parameter-sensitivity report can use the book's statistics of the optimization profile. #10 builds the walk-forward splitter that the book describes. No code in the repo uses the book yet.

**Read.** Read on 2026-11-27 from the PDF of the whole book, which the maintainer supplied. I read every chapter, the notes and the index in the author's own words. The figures are screenshots of charts, and I read no numbers from them. I recomputed the chapter 11 walk-forward table, its Walk-Forward Efficiency, and the worked examples of PROM, the Kelly formula and the standard error.

## Summary

**Claim.** A trading strategy is worth trading only after an eight-step process. That process ends in a walk-forward analysis (WFA), which judges the strategy only on out-of-sample trades. The author calls WFA "the only 99 percent foolproof method of optimizing a trading strategy". Overfitting is optimization done wrongly, not a property of optimization.

**Method.** The book is a practitioner's procedure, illustrated with the author's own futures strategies. The steps:

- **Preliminary tests** (chapter 8): check the code by hand, then run one parameter set on 5 to 10 unrelated markets over five 2-year periods.
- **Optimization** (chapter 10): a grid or directed search, ranked by an objective function. Then judge the whole optimization profile, not only the top parameter set.
- **The objective function** (chapter 9): the author prefers pessimistic return on margin (PROM). PROM cuts the number of wins by its square root, and adds the square root to the number of losses.
- **Walk-forward analysis** (chapter 11): optimize on one window, trade the top set on the next window, step forward, and join the out-of-sample segments. Walk-Forward Efficiency (WFE) is the annualized out-of-sample profit divided by the annualized in-sample profit.
- **Evaluation** (chapter 12): risk-adjusted return, maximum drawdown, model efficiency against "Perfect Profit", and the spread of profit over the years.
- **Real-time trading** (chapter 14): compare live statistics with the evaluation profile, and stop at a strategy stop-loss.

**Findings, as the source reports them.** The book's only full walk-forward example is a strategy RSI_CT on S&P 500 futures, with 36-month optimization windows and 6-month out-of-sample windows.

| Setting | Number | Value |
| --- | --- | --- |
| Chapter 10: share of profitable parameter sets for a sound strategy | guideline | at least 20% |
| Chapter 10, Tables 10.1 to 10.3: three example profiles | share of profitable parameter sets | 3.7%, 22.4% and 67.1% |
| Chapter 6: out-of-sample window against the optimization window | guideline | 1/8 to 1/3 |
| Chapter 11: the same | guideline | 25% to 35% |
| Chapter 6 and 13: degrees of freedom left after the rules and indicators | guideline | at least 90% |
| Chapter 6 and 13: number of trades | guideline | at least 30 |
| Chapter 11: WFE of a sound strategy | guideline | above 50% or 60% |
| Chapter 11, Table 11.1: RSI_CT, 30 out-of-sample windows, 1993–2007 | total out-of-sample profit | $168,113 |
| The same | WFE | 135% |
| Chapter 12: model efficiency of a very good strategy | guideline | above 5% |
| Chapter 12 and 14: required capital | formula | margin + 2 or 3 × maximum drawdown |
| Chapter 14: a live statistic that needs an explanation | band | below 50% or above 150% of the evaluation value |

I recomputed Table 11.1. Its 30 windows sum to $168,113, and 18 of them are profitable. The WFE of 135% follows from $11,208 a year out of sample against $8,278 in sample.

## Where the claims go beyond the evidence

**"99 percent foolproof" rests on one example.** The book shows one walk-forward analysis, on one strategy and one market. It gives no simulation, no strategies with known skill, and no comparison with other methods.

**The walk-forward has no test of significance.** In Table 11.1, 18 of 30 windows are profitable. If each window were a fair coin, the chance of 18 or more is 0.18. The book reads the result as proof that "this trading strategy worked".

**Choosing the windows by walk-forward spends the out-of-sample data.** The book treats the two window lengths as strategy parameters, chosen empirically by WFA. Chosen on the out-of-sample results, they make those results in-sample again. The book doesn't count this search.

**No count of trials anywhere.** The book warns against overscanning and hindsight, but never counts how many strategies, rules or parameter sets the strategist tried. The rules of thumb (20% profitable sets, WFE above 50%) have no null distribution behind them.

**Inconsistencies in the walk-forward example.**

- The text and Table 11.2 give a total profit of $154,350. Table 11.1 sums to $168,113, and the WFE uses $168,113.
- The text says 19 of 30 windows were profitable (63%). Table 11.1 shows 18 (60%).
- The specification says 1990–2005, and the out-of-sample windows run to 2007.
- The single walk-forward example in chapter 11 optimizes on 2000–2003 and trades 1/1/2003 to 6/30/2003. That test window lies inside the optimization window. Its in-sample profit is $47,390 in one place and $47,360 in another.

**Errors in the formulas.**

- PROM's formula subtracts the square root from the number of losses. Its definitions, and its worked example, add it.
- The "Kelly formula" divides the win rate minus the loss rate by the win/loss ratio. That isn't Kelly's fraction. For the book's inputs Kelly gives 22.9%, not 7.14%.
- In the same example, $17,850 is first written 17.65 contracts.

**The live check has no statistics.** Chapter 14 says a strategy cannot be judged "too quickly", and needs "a statistically significant number of trades". It gives no number of trades or months for live trading. The 50%–150% band has no stated error rate.

**A commercial interest.** The book recommends WFA and tools that the author's firm sells, and the notes name them.

**Credit.** The book insists on out-of-sample judgment, on judging the whole optimization profile rather than its peak, and on fixing the live checks before trading starts. It admits that optimization tools can mislead, and calls overfitting the strategist's error.

## Use in this repo

**A design for #11's sensitivity report.** Chapter 10's profile statistics give #11 a concrete report, where #11 says "no standard statistic exists":

- the share of parameter sets that beat the baseline.
- the mean and standard deviation of the metric over all sets.
- the top set's distance from the mean, in standard deviations.
- the top set's metric averaged with its neighbours (Table 10.4), which ranks a plateau above a spike.

These describe the profile only. PBO and DSR must still give the error, because the book's thresholds have no null.

**Window lengths are trials.** If #10's walk-forward splitter lets anyone tune the window lengths, each length tried is a trial in #7's ledger. Better, fix them before the run, for example from the book's 25%–35% rule.

**Report Walk-Forward Efficiency, but don't decide on it.** WFE is cheap once #10 exists, and it shows the decay from in-sample to out-of-sample. All That Glitters (`all-that-glitters.md`) measures the same decay. WFE has no error, so the verdict (#12) should not use it as a threshold.

**PROM is a crude interval.** PROM shrinks results with few trades, as a lower confidence bound does. The repo's PSR and Sortino intervals (#8) do this with a stated error, so PROM adds nothing to the verdict.

**The live check fits the paper-trading stage.** Chapter 14 compares the live statistics with the evaluation profile, and stops a strategy at a fixed multiple of its maximum drawdown. The repo's `prelive` and `live` statuses (`open_familyoffice/units.py`) could record both. The 2026 Sharpe paper (`how-to-use-the-sharpe-ratio.md`) gives the same check with an error: live PSR against the backtest Sharpe ratio.

**The book doesn't say how long to paper trade.** It answers the issue's third question only with "a statistically significant number of trades". MinTRL (#8) and RQ5 (#32) give that number.

**A question for the maintainer.** Should the walk-forward window lengths be fixed in the protocol, or tuned and counted in the ledger as trials?
