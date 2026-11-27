# Nonstandard Errors

**Citation.** Albert J. Menkveld (VU Amsterdam and Tinbergen Institute), Anna Dreber, Felix Holzmeister, Juergen Huber, Magnus Johannesson, Michael Kirchler, Sebastian Neusüß, Michael Razen and Utz Weitzel. About 330 coauthors follow them. "Nonstandard Errors." *The Journal of Finance* 79(3), June 2024, pp. 2339–2390, CC BY 4.0. [doi.org/10.1111/jofi.13337](https://doi.org/10.1111/jofi.13337). Submitted November 2021, accepted February 2023. A pre-analysis plan is on OSF ([osf.io/h82aj](https://osf.io/h82aj/)). The journal's supporting information holds the replication code and an Internet Appendix. The Deutsche Börse data are proprietary. Swedish, Austrian and Dutch research funds and foundations paid for the work, and the nine coordinators declare no conflicts.

**Status.** **Planned.** #11 holds the evaluator's parameter-sensitivity report, which is the repo's own version of this paper's question. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the published PDF in Warwick's repository ([wrap.warwick.ac.uk/176566](https://wrap.warwick.ac.uk/176566)), 52 pages. Wiley refused the automated fetch. A subagent extracted the whole text with `pdftotext` and read the body, the footnotes and Appendices B to F. It read Figures 2, 3, 4, 6 and 7 as page images. I checked the quotes below against the text, and recomputed the IDR effects from Table III. Nobody read the Internet Appendix, the replication code or the pre-analysis plan.

## Summary

**Claim.** When many researchers test the same hypotheses on the same data, their estimates disagree. This "nonstandard error" (NSE), from their analytical choices, is about as large as the standard error. Peer feedback halves it.

**Method.**

- **The experiment (#fincap).** 164 research teams got the same data: 720 million trades in EuroStoxx 50 index futures, 2002 to 2018. Each team tested the same six hypotheses about yearly trends, such as market efficiency and the share of client volume. Each chose its own measure and model.
- **Four stages.** In stage 1 the teams worked in secret and submitted a paper with code. In stage 2 two peer evaluators commented on each paper. In stage 3 the teams saw the five best papers. In stage 4 they could report final numbers without code.
- **The measure.** The NSE of a hypothesis is the interquartile range (IQR) of the teams' estimates. The interdecile range (IDR) is also reported.
- **The tests.** Each team's estimate against the median, with its own standard error, corrected for 164 tests. Quantile regressions of the estimates on team quality, reproducibility and peer rating. A survey of what the teams expected the dispersion to be. A "multiverse" that reruns the main forks of the analysis.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Stage 1, market efficiency (H1) | median estimate, NSE (IQR), IDR | −1.1%, 6.7%, 27.3% |
| The same | median standard error | 2.5% |
| The same | the standard error's Gaussian IQR | "1.35 × 2.5% = 3.4%" |
| Stage 1, NSE across H1 to H6 | IQR | 6.7, 7.5, 1.2, 5.9, 0.8, 21.4 |
| The same | average IQR, average IDR | 7.2, 56.3 |
| Stage 1, every hypothesis | test of no NSE | rejected at 0.5%, family p < 0.0001 |
| The same | effective number of tests | 21 to 86 |
| One SD more reproducibility | change in IQR | −25.0% |
| One SD higher peer rating | change in IQR | −33.3% |
| One SD more team quality | change in IQR | +2.8% |
| Stages 1 to 4 | average IQR | 7.2, 6.2, 4.5, 3.8 (−47.2%) |
| The same | average IDR | 56.3, 33.3, 21.2, 17.9 (−68.2%) |
| Teams' beliefs, pooled | predicted SD against realised SD | 71.7% below |
| Relative-change model, by sampling frequency | median annualised return | −23,000% daily, −200% monthly, −4.56% yearly |

One team reported +74,491% for H1, and another −6,275,383% for H4. That is why the paper uses the IQR, not the standard deviation.

## Where the claims go beyond the evidence

**"Peer feedback reduces NSEs by half" includes copying.** For the IQR, the largest drop is from stage 2 to stage 3, when the teams saw the five best papers. In stage 4 they could report numbers without code. Part of the convergence may be herding, not better analysis. The paper doesn't test the change between consecutive stages directly, and most of those changes are not significant.

**The NSE ≈ SE comparison is one example.** The introduction rests it on H1's median standard error. Table I shows that the ratio varies by hypothesis.

**"Upper bound" is argued, not tested.** The authors argue that published work has had more review, so its dispersion is smaller. They also note that p-hacking "potentially introduces bias". Selection in publication could hide dispersion, not remove it.

**The data are one market and one kind of question.** The hypotheses are trends in market microstructure, not trading strategies.

**Errors in the text.**

- The conclusion gives effective numbers of tests "between 13 and 91", and the text says "164/24 = 6.8". Table II gives 21 to 86. The conclusion's t-threshold of 2.9 rests on the 13.
- The text gives the IDR effect of paper quality as "13.6 pps (−17.9%)". Table III gives (−0.626 − 0.766) × 7.2 = −10.0, and Figure 2 shows 56.3 to 46.2. The same formula reproduces the other two IDR effects: −6.6 against the text's 6.7, and −7.4 against 7.5.
- The abstract says team quality "significantly raises NSEs by 2.8%". The paper never tests the change in IQR itself, and one of its two coefficients (Q25, 0.004) is not significant.
- The conclusion gives H1's median as "1.1%". It is −1.1%.

**Credit.** The authors preregistered the design and report where they departed from it. They state that some teams may have reported standard errors that ignore autocorrelation or heteroskedasticity. They also state that the multiverse explains little of the real dispersion, and that journal refereeing is outside the study. Every team was guaranteed coauthorship, so no one had a reason to p-hack.

## Use in this repo

**A strategy's result is a distribution over choices.** Here, one data set and one question gave a spread of estimates as wide as the standard error. A backtest has the same forks: data cleaning, sampling frequency, outlier treatment, the return model and the sign conventions. #11's sensitivity report should rerun a strategy across these forks, not only across its own parameters, and report the spread beside the standard error.

**Annualise once, from the right frequency.** The paper's −23,000% comes from compounding a daily relative change to a year. The Lo review (`docs/literature/statistics-of-sharpe-ratios.md`) shows the same problem for Sharpe ratios. #8 should define one annualisation and use it everywhere.

**Agents are many analysts.** Several agents can build strategies on the same data. Their disagreement is this paper's NSE, and each one's choices are trials. The trial ledger (#7) should record the forks each strategy took, so that the harness (#87) can count them as trials and measure their spread.

**Reproducibility narrowed the spread.** More reproducible papers had a 25% smaller IQR. The repo's rule that every result comes from committed code and registry data serves the same end.

**The multiple-testing threshold agrees with Harvey & Liu.** The paper's t-threshold of about 3 matches the haircut review (`docs/literature/backtesting-haircut-sharpe.md`). Its own effective-test numbers would give a slightly higher threshold.

**A question for the maintainer.** Should #11 vary the analytical forks, such as frequency, cleaning and the return model, as well as each strategy's parameters? That widens #11's scope.
